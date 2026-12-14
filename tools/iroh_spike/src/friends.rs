//! 0213: the Friend Code service (docs/friend-codes.md).
//!
//! One long-lived endpoint per Cemu run, bound with the player's persistent secret key: its endpoint id is the player's
//! Friend Code (`code::encode_friend`). It only talks to the friends in its list:
//!
//! - **Mutual.** It dials the friends in its list, and accepts a connection only from an endpoint id in its list (anyone
//!   else is closed with `close::NOT_ADDED` right after the handshake). So a connection exists only when both players have
//!   added each other; a dialer told `NOT_ADDED` shows that friend as "pending" (they haven't added you yet) and asks again
//!   slowly.
//! - **Relay only.** The endpoint has no IP transport (`clear_ip_transports`): every packet goes through the relay (n0's
//!   public relays, or the configured one). Someone who has your code but isn't your friend can learn that you are online
//!   and which relay you use, never an IP address (iroh starts NAT traversal before an application can refuse a
//!   connection, so a direct path would leak addresses to anyone holding the code). The room's own link (the invite code's
//!   endpoint, made per room) keeps its direct path.
//! - **Presence.** Each connection carries datagrams holding this side's whole state (an opaque presence blob and an
//!   opaque profile blob that Cemu fills: the name, the greeting, the Mii, the room state), sent when it changes and every
//!   `HEARTBEAT` (a lost datagram is replaced by the next one). The library never reads the blobs.
//! - **Picture (0225).** This player's profile picture (an opaque blob Cemu fills: a 64 x 64 PNG) goes to each connected
//!   friend once per connection and again when it changes, on a QUIC unidirectional stream ("S4FI", the version 1, the length
//!   (u32, little-endian), the bytes; at most `MAX_PICTURE`; a length 0 removes it). A build before 0225 never accepts a
//!   stream: the stream is left unread there and the connection goes on as before (its datagrams unchanged).
//! - **One connection per pair.** Both may dial at once: the connection dialed by the side with the smaller endpoint id is
//!   kept, the other closed with `close::DUPLICATE`.
//!
//! Nothing here logs or returns an IP address.

use std::{
    sync::{Arc, Mutex},
    time::{Duration, Instant},
};

use bytes::Bytes;
use iroh::{
    address_lookup::{AddrFilter, DnsAddressLookup, PkarrPublisher, PkarrResolver},
    endpoint::{presets, Connection, ConnectionError, PortmapperConfig, VarInt},
    Endpoint, EndpointAddr, PublicKey, RelayMode, RelayUrl, SecretKey,
};

use crate::{code, code_error, err, flags, n0_relay, HINT_CUSTOM, HINT_NONE};

/// The QUIC application protocol of the friends service (its own, never a room's).
pub const ALPN: &[u8] = b"smash4-friends/1";
/// The most friends in a list.
pub const MAX_FRIENDS: usize = 100;
/// 0216: the most distinct refused endpoint ids kept for the incoming count.
pub const MAX_INCOMING: usize = 1000;
/// The largest profile / presence blob (bytes).
pub const MAX_PROFILE: usize = 512;
pub const MAX_PRESENCE: usize = 256;
/// 0225: the largest profile picture (bytes; the 64 x 64 PNG Cemu sends is at most 48 x 1100 bytes).
pub const MAX_PICTURE: usize = 64 * 1024;
const PICTURE_MAGIC: &[u8; 4] = b"S4FI";
const PICTURE_VERSION: u8 = 1;
const PICTURE_TIMEOUT: Duration = Duration::from_secs(60);
/// The state is sent again this often on every connection (and at once when it changes).
pub const HEARTBEAT: Duration = Duration::from_secs(10);
const CONNECT_TIMEOUT: Duration = Duration::from_secs(20);
const ONLINE_TIMEOUT: Duration = Duration::from_secs(10);
const TICK: Duration = Duration::from_millis(100);

/// Application close codes on a friends connection.
pub mod close {
    /// The other side hasn't added this side's code (yet).
    pub const NOT_ADDED: u32 = 2;
    /// The other side removed this side from its list.
    pub const REMOVED: u32 = 3;
    /// A second connection between the same two players (the other one is kept).
    pub const DUPLICATE: u32 = 4;
    /// The other side's service is closing (Cemu quits).
    pub const BYE: u32 = 5;
    /// A message that isn't this protocol.
    pub const BAD: u32 = 6;
}

/// A friend's state as this side sees it.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(i32)]
pub enum FriendState {
    /// Not reached (Cemu not running there, or no route yet); asked again with a back-off.
    Offline = 0,
    /// A connection is up, its first state message not come yet.
    Connecting = 1,
    /// Reached, but they haven't added this player's code (or removed it).
    Pending = 2,
    /// Mutual friends, connected: their profile and presence are current.
    Online = 3,
}

/// The service's own state.
pub mod svc {
    pub const STARTING: i32 = 1;
    /// The relay is reached: friends can reach this player.
    pub const ONLINE: i32 = 2;
    /// Bound, but no relay reached yet (offline, or the relay blocked); it keeps trying.
    pub const NO_RELAY: i32 = 3;
    pub const CLOSED: i32 = 5;
    pub const FAILED: i32 = 6;
}

/// A friend, as `friend_info` / `s4f_friend` give it. Mirrors `S4fFriend` in the header.
#[derive(Clone, Copy)]
#[repr(C)]
pub struct FriendInfo {
    pub state: i32,
    /// The round trip on the connection (ms), -1 when not connected.
    pub rtt_ms: i32,
    /// Seconds since `state` last changed.
    pub seconds: i32,
    /// Why the last connection ended / the last dial failed (a `close::*` code, or an `err::*` code < 0; 0 none).
    pub reason: i32,
    pub profile_len: i32,
    pub presence_len: i32,
    /// Counts up whenever this friend's state, profile or presence changed.
    pub updates: u32,
    /// Connections made with this friend since the service started.
    pub connections: u32,
    /// The friend's code, NUL-terminated.
    pub code: [u8; 80],
    pub profile: [u8; MAX_PROFILE],
    pub presence: [u8; MAX_PRESENCE],
}

impl Default for FriendInfo {
    fn default() -> Self {
        FriendInfo {
            state: 0,
            rtt_ms: -1,
            seconds: 0,
            reason: 0,
            profile_len: 0,
            presence_len: 0,
            updates: 0,
            connections: 0,
            code: [0; 80],
            profile: [0; MAX_PROFILE],
            presence: [0; MAX_PRESENCE],
        }
    }
}

const _: () = assert!(std::mem::size_of::<FriendInfo>() == 32 + 80 + MAX_PROFILE + MAX_PRESENCE);

/// The service, as `status` / `s4f_status` give it. Mirrors `S4fStatus` in the header.
#[derive(Debug, Clone, Copy, Default)]
#[repr(C)]
pub struct ServiceStatus {
    /// `svc::*`
    pub state: i32,
    pub error: i32,
    pub friends: i32,
    pub online: i32,
    pub pending: i32,
    /// Connections refused because their code isn't in this list (someone who has this code, not a friend here).
    pub refused: u32,
    /// Counts up whenever anything `friend_info` gives changed.
    pub updates: u32,
    /// 0216: the players who added this code and aren't in this list (distinct endpoint ids whose connection was refused since the
    /// service started; one added to the list leaves the count). The window shows the count only (the user's choice): a
    /// stranger's profile is never accepted.
    pub incoming: u32,
}

/// A secret key's Friend Code. `custom_relay`: the code names the configured relay (both players must configure the same
/// one); else no relay is named and friends find this player through n0's discovery (its relay only, never an address).
pub fn code_for_secret(secret: &[u8; 32], custom_relay: bool) -> String {
    let id = SecretKey::from_bytes(secret).public();
    code::encode_friend(if custom_relay { HINT_CUSTOM } else { HINT_NONE }, id.as_bytes())
}

/// Checks a Friend Code without any network (OK, or a code error).
pub fn check_friend_code(text: &str) -> i32 {
    match code::decode_friend(text) {
        Ok((_, id)) if PublicKey::from_bytes(&id).is_ok() => err::OK,
        Ok(_) => err::CODE_CHECKSUM,
        Err(e) => code_error(e),
    }
}

/// A new random secret key (32 bytes) for a player who has none yet.
pub fn new_secret() -> [u8; 32] {
    SecretKey::generate().to_bytes()
}

struct Friend {
    id: [u8; 32],
    hint: u8,
    code: String,
    state: FriendState,
    since: Instant,
    reason: i32,
    conn: Option<(u64, Connection)>,
    profile: Vec<u8>,
    presence: Vec<u8>,
    next_dial: Instant,
    backoff_ms: u64,
    dialing: bool,
    updates: u32,
    connections: u32,
    sent_seq: u32,
    sent_at: Option<Instant>,
    /// 0225: the friend's picture (empty: none), the count of pictures taken, this side's picture's seq sent on this connection
    picture: Vec<u8>,
    picture_updates: u32,
    picture_sent: u32,
}

impl Friend {
    fn set_state(&mut self, s: FriendState, reason: i32) {
        if self.state != s {
            self.state = s;
            self.since = Instant::now();
        }
        self.reason = reason;
        self.updates = self.updates.wrapping_add(1);
    }
}

struct Inner {
    state: i32,
    error: i32,
    endpoint: Option<Endpoint>,
    my_id: [u8; 32],
    friends: Vec<Friend>,
    profile: Vec<u8>,
    presence: Vec<u8>,
    seq: u32,
    /// 0225: this side's picture and its seq (0: never set: nothing sent)
    picture: Vec<u8>,
    picture_seq: u32,
    refused: u32,
    /// 0216: the endpoint ids refused (distinct, at most MAX_INCOMING; `status` counts those not in the list)
    incoming: Vec<[u8; 32]>,
    updates: u32,
    next_token: u64,
    retry_min_ms: u64,
    retry_max_ms: u64,
    pending_ms: u64,
    closing: bool,
}

struct Shared {
    inner: Mutex<Inner>,
}

impl Shared {
    fn lock(&self) -> std::sync::MutexGuard<'_, Inner> {
        self.inner.lock().unwrap_or_else(|p| p.into_inner())
    }
}

#[derive(Clone)]
struct Config {
    relay: Option<RelayUrl>,
    flags: u32,
}

/// The friends service: a runtime (two worker threads) and one endpoint with the persistent key.
pub struct Friends {
    rt: Option<tokio::runtime::Runtime>,
    cfg: Config,
    shared: Arc<Shared>,
}

fn varint(c: u32) -> VarInt {
    VarInt::from_u32(c)
}

/// The state datagram: "S4F", version 1, kind 1, seq (LE), presence (u16 LE length + bytes), profile (the same).
fn encode_state(seq: u32, presence: &[u8], profile: &[u8]) -> Bytes {
    let mut d = Vec::with_capacity(13 + presence.len() + profile.len());
    d.extend_from_slice(b"S4F");
    d.push(1);
    d.push(1);
    d.extend_from_slice(&seq.to_le_bytes());
    d.extend_from_slice(&(presence.len() as u16).to_le_bytes());
    d.extend_from_slice(presence);
    d.extend_from_slice(&(profile.len() as u16).to_le_bytes());
    d.extend_from_slice(profile);
    Bytes::from(d)
}

fn decode_state(d: &[u8]) -> Option<(u32, Vec<u8>, Vec<u8>)> {
    if d.len() < 13 || &d[..3] != b"S4F" || d[3] != 1 || d[4] != 1 {
        return None;
    }
    let seq = u32::from_le_bytes([d[5], d[6], d[7], d[8]]);
    let pl = u16::from_le_bytes([d[9], d[10]]) as usize;
    if pl > MAX_PRESENCE || d.len() < 11 + pl + 2 {
        return None;
    }
    let presence = d[11..11 + pl].to_vec();
    let o = 11 + pl;
    let fl = u16::from_le_bytes([d[o], d[o + 1]]) as usize;
    if fl > MAX_PROFILE || d.len() != o + 2 + fl {
        return None;
    }
    Some((seq, presence, d[o + 2..].to_vec()))
}

/// 0225: a picture stream's bytes: "S4FI", the version, the length (u32, little-endian), the picture
fn encode_picture(p: &[u8]) -> Bytes {
    let mut b = Vec::with_capacity(9 + p.len());
    b.extend_from_slice(PICTURE_MAGIC);
    b.push(PICTURE_VERSION);
    b.extend_from_slice(&(p.len() as u32).to_le_bytes());
    b.extend_from_slice(p);
    Bytes::from(b)
}

fn decode_picture(d: &[u8]) -> Option<Vec<u8>> {
    if d.len() < 9 || &d[..4] != PICTURE_MAGIC || d[4] != PICTURE_VERSION {
        return None;
    }
    let n = u32::from_le_bytes([d[5], d[6], d[7], d[8]]) as usize;
    if n > MAX_PICTURE || d.len() != 9 + n {
        return None;
    }
    Some(d[9..].to_vec())
}

/// 0225: this side's picture to a friend on a new unidirectional stream (a build before 0225 never reads it: harmless)
async fn send_picture(c: Connection, p: Bytes) {
    let _ = tokio::time::timeout(PICTURE_TIMEOUT, async move {
        let mut s = c.open_uni().await.ok()?;
        s.write_all(&p).await.ok()?;
        s.finish().ok()?;
        Some(())
    })
    .await;
}

impl Friends {
    /// Starts the service with this secret key (`new_secret`'s, kept by the caller). `relay`: `None` for n0's public relays
    /// and discovery; a URL for a relay of one's own (every friend must use the same one). Returns at once; watch `status`.
    pub fn new(secret: &[u8; 32], relay: Option<&str>, flags_: u32) -> Result<Friends, i32> {
        let relay = match relay {
            Some(s) if !s.trim().is_empty() => Some(s.trim().parse::<RelayUrl>().map_err(|_| err::INVALID_ARG)?),
            _ => None,
        };
        let rt = tokio::runtime::Builder::new_multi_thread()
            .worker_threads(2)
            .thread_name("smash4-friends")
            .enable_all()
            .build()
            .map_err(|_| err::RUNTIME)?;
        let key = SecretKey::from_bytes(secret);
        let my_id = *key.public().as_bytes();
        let shared = Arc::new(Shared {
            inner: Mutex::new(Inner {
                state: svc::STARTING,
                error: 0,
                endpoint: None,
                my_id,
                friends: Vec::new(),
                profile: Vec::new(),
                presence: Vec::new(),
                seq: 1,
                picture: Vec::new(),
                picture_seq: 0,
                refused: 0,
                incoming: Vec::new(),
                updates: 0,
                next_token: 1,
                retry_min_ms: 5_000,
                retry_max_ms: 60_000,
                pending_ms: 60_000,
                closing: false,
            }),
        });
        let f = Friends { rt: Some(rt), cfg: Config { relay, flags: flags_ }, shared };
        f.rt().spawn(run_service(f.shared.clone(), f.cfg.clone(), key));
        Ok(f)
    }

    fn rt(&self) -> &tokio::runtime::Runtime {
        self.rt.as_ref().expect("runtime")
    }

    /// This player's Friend Code.
    pub fn my_code(&self) -> String {
        let id = self.shared.lock().my_id;
        code::encode_friend(if self.cfg.relay.is_some() { HINT_CUSTOM } else { HINT_NONE }, &id)
    }

    /// Adds a friend's code (dialed at once). OK, or a code error, OWN_CODE, LIST_FULL, RELAY_MISMATCH. Adding a code
    /// already in the list is OK (nothing changes).
    pub fn add(&self, code_text: &str) -> i32 {
        let (hint, id) = match code::decode_friend(code_text) {
            Ok(v) => v,
            Err(e) => return code_error(e),
        };
        if PublicKey::from_bytes(&id).is_err() {
            return err::CODE_CHECKSUM;
        }
        if hint == HINT_CUSTOM && self.cfg.relay.is_none() {
            return err::RELAY_MISMATCH;
        }
        let mut g = self.shared.lock();
        if id == g.my_id {
            return err::OWN_CODE;
        }
        if g.friends.iter().any(|f| f.id == id) {
            return err::OK;
        }
        if g.friends.len() >= MAX_FRIENDS {
            return err::LIST_FULL;
        }
        let now = Instant::now();
        g.friends.push(Friend {
            id,
            hint,
            code: code::encode_friend(hint, &id),
            state: FriendState::Offline,
            since: now,
            reason: 0,
            conn: None,
            profile: Vec::new(),
            presence: Vec::new(),
            next_dial: now,
            backoff_ms: 0,
            dialing: false,
            updates: 0,
            connections: 0,
            sent_seq: 0,
            sent_at: None,
            picture: Vec::new(),
            picture_updates: 0,
            picture_sent: 0,
        });
        g.updates = g.updates.wrapping_add(1);
        err::OK
    }

    /// Removes a friend: a connection with them is closed with `close::REMOVED` (they see this player as pending), and
    /// their next connection is refused. OK, or INVALID_ARG when the code isn't in the list.
    pub fn remove(&self, code_text: &str) -> i32 {
        let id = match code::decode_friend(code_text) {
            Ok((_, id)) => id,
            Err(e) => return code_error(e),
        };
        let conn = {
            let mut g = self.shared.lock();
            let Some(i) = g.friends.iter().position(|f| f.id == id) else { return err::INVALID_ARG };
            let f = g.friends.remove(i);
            g.updates = g.updates.wrapping_add(1);
            f.conn
        };
        if let Some((_, c)) = conn {
            c.close(varint(close::REMOVED), b"removed");
        }
        err::OK
    }

    /// This player's profile blob (sent to every connected friend; at most MAX_PROFILE bytes).
    pub fn set_profile(&self, data: &[u8]) -> i32 {
        if data.len() > MAX_PROFILE {
            return err::TOO_BIG;
        }
        let mut g = self.shared.lock();
        if g.profile != data {
            g.profile = data.to_vec();
            g.seq = g.seq.wrapping_add(1);
        }
        err::OK
    }

    /// This player's presence blob (at most MAX_PRESENCE bytes).
    pub fn set_presence(&self, data: &[u8]) -> i32 {
        if data.len() > MAX_PRESENCE {
            return err::TOO_BIG;
        }
        let mut g = self.shared.lock();
        if g.presence != data {
            g.presence = data.to_vec();
            g.seq = g.seq.wrapping_add(1);
        }
        err::OK
    }

    /// 0225: this player's profile picture (an opaque blob, at most MAX_PICTURE bytes; empty: none). Each connected friend gets
    /// it on a stream now, and every friend connected later at its connection.
    pub fn set_picture(&self, data: &[u8]) -> i32 {
        if data.len() > MAX_PICTURE {
            return err::TOO_BIG;
        }
        let mut g = self.shared.lock();
        if g.picture != data || g.picture_seq == 0 {
            g.picture = data.to_vec();
            g.picture_seq = g.picture_seq.wrapping_add(1).max(1);
        }
        err::OK
    }

    /// 0225: friend `i`'s picture into `out` (its length, which may be more than `out` holds: then nothing is copied) and the
    /// count of pictures taken from them (changes when the picture does).
    pub fn friend_picture(&self, i: i32, out: &mut [u8]) -> Result<(usize, u32), i32> {
        let g = self.shared.lock();
        if i < 0 || i as usize >= g.friends.len() {
            return Err(err::INVALID_ARG);
        }
        let f = &g.friends[i as usize];
        if f.picture.len() <= out.len() {
            out[..f.picture.len()].copy_from_slice(&f.picture);
        }
        Ok((f.picture.len(), f.picture_updates))
    }

    /// The retry delays (ms): an unreachable friend is dialed again after `min`, doubling up to `max`; a pending one
    /// (hasn't added this code) every `pending`. Defaults 5 s / 60 s / 60 s (the tests shorten them).
    pub fn set_retry(&self, min_ms: u32, max_ms: u32, pending_ms: u32) -> i32 {
        if min_ms == 0 || max_ms < min_ms || pending_ms == 0 {
            return err::INVALID_ARG;
        }
        let mut g = self.shared.lock();
        g.retry_min_ms = min_ms as u64;
        g.retry_max_ms = max_ms as u64;
        g.pending_ms = pending_ms as u64;
        err::OK
    }

    pub fn status(&self) -> ServiceStatus {
        let g = self.shared.lock();
        ServiceStatus {
            state: g.state,
            error: g.error,
            friends: g.friends.len() as i32,
            online: g.friends.iter().filter(|f| f.state == FriendState::Online).count() as i32,
            pending: g.friends.iter().filter(|f| f.state == FriendState::Pending).count() as i32,
            refused: g.refused,
            updates: g.updates.wrapping_add(g.friends.iter().fold(0u32, |a, f| a.wrapping_add(f.updates))),
            incoming: g.incoming.iter().filter(|id| !g.friends.iter().any(|f| f.id == **id)).count() as u32,
        }
    }

    pub fn friend_count(&self) -> i32 {
        self.shared.lock().friends.len() as i32
    }

    /// Friend `i` (0 .. friend_count - 1, in the order added).
    pub fn friend_info(&self, i: i32) -> Result<FriendInfo, i32> {
        let g = self.shared.lock();
        if i < 0 || i as usize >= g.friends.len() {
            return Err(err::INVALID_ARG);
        }
        let f = &g.friends[i as usize];
        let mut out = FriendInfo {
            state: f.state as i32,
            seconds: f.since.elapsed().as_secs().min(i32::MAX as u64) as i32,
            reason: f.reason,
            profile_len: f.profile.len() as i32,
            presence_len: f.presence.len() as i32,
            updates: f.updates,
            connections: f.connections,
            ..FriendInfo::default()
        };
        if let Some((_, c)) = &f.conn {
            out.rtt_ms = c.paths().iter().find(|p| p.is_selected()).map(|p| p.rtt().as_millis().min(i32::MAX as u128) as i32).unwrap_or(-1);
        }
        let n = f.code.len().min(79);
        out.code[..n].copy_from_slice(&f.code.as_bytes()[..n]);
        out.profile[..f.profile.len()].copy_from_slice(&f.profile);
        out.presence[..f.presence.len()].copy_from_slice(&f.presence);
        Ok(out)
    }

    /// Closes every connection (friends see this player go offline at once) and the endpoint. Blocks for at most about
    /// half a second.
    pub fn close(mut self) {
        let (ep, conns) = {
            let mut g = self.shared.lock();
            g.closing = true;
            g.state = svc::CLOSED;
            let conns: Vec<Connection> = g.friends.iter_mut().filter_map(|f| f.conn.take().map(|(_, c)| c)).collect();
            (g.endpoint.take(), conns)
        };
        for c in conns {
            c.close(varint(close::BYE), b"bye");
        }
        if let Some(rt) = self.rt.take() {
            if let Some(ep) = ep {
                let _ = rt.block_on(async { tokio::time::timeout(Duration::from_millis(400), ep.close()).await });
            }
            rt.shutdown_timeout(Duration::from_millis(100));
        }
    }
}

impl Drop for Friends {
    fn drop(&mut self) {
        if let Some(rt) = self.rt.take() {
            rt.shutdown_background();
        }
    }
}

async fn bind(cfg: &Config, key: SecretKey) -> Result<Endpoint, i32> {
    let mut b = Endpoint::builder(presets::Minimal).secret_key(key);
    b = b.relay_mode(match &cfg.relay {
        Some(u) => RelayMode::custom([u.clone()]),
        None => RelayMode::Default,
    });
    // relay only, always (the module's comment: no address of this player ever reaches someone who only has the code)
    b = b.clear_ip_transports();
    b = b.portmapper_config(PortmapperConfig::Disabled);
    if cfg.flags & flags::NO_DISCOVERY == 0 {
        b = b.addr_filter(AddrFilter::relay_only());
        b = b
            .address_lookup(PkarrPublisher::n0_dns())
            .address_lookup(PkarrResolver::n0_dns())
            .address_lookup(DnsAddressLookup::n0_dns());
    }
    b = b.alpns(vec![ALPN.to_vec()]);
    b.bind().await.map_err(|_| err::BIND_FAILED)
}

async fn run_service(shared: Arc<Shared>, cfg: Config, key: SecretKey) {
    let ep = match bind(&cfg, key).await {
        Ok(ep) => ep,
        Err(e) => {
            let mut g = shared.lock();
            g.state = svc::FAILED;
            g.error = e;
            return;
        }
    };
    {
        let closing = {
            let mut g = shared.lock();
            if !g.closing {
                g.endpoint = Some(ep.clone());
            }
            g.closing
        };
        if closing {
            ep.close().await;
            return;
        }
    }
    // the relay: ONLINE once reached; NO_RELAY meanwhile (iroh keeps trying by itself)
    {
        let (s, e) = (shared.clone(), ep.clone());
        tokio::spawn(async move {
            if tokio::time::timeout(ONLINE_TIMEOUT, e.online()).await.is_err() {
                {
                    let mut g = s.lock();
                    if g.state == svc::STARTING {
                        g.state = svc::NO_RELAY;
                    }
                }
                e.online().await;
            }
            let mut g = s.lock();
            if !g.closing {
                g.state = svc::ONLINE;
                g.updates = g.updates.wrapping_add(1);
            }
        });
    }
    // incoming: friends in the list only
    {
        let (s, e) = (shared.clone(), ep.clone());
        tokio::spawn(async move {
            while let Some(incoming) = e.accept().await {
                let s2 = s.clone();
                tokio::spawn(async move {
                    let Ok(Ok(conn)) = tokio::time::timeout(CONNECT_TIMEOUT, std::future::IntoFuture::into_future(incoming)).await else {
                        return;
                    };
                    if conn.alpn() != ALPN {
                        conn.close(varint(close::BAD), b"wrong protocol");
                        return;
                    }
                    install(s2, conn, false);
                });
            }
        });
    }
    // the scheduler: dials the friends due, sends the state where it changed or the heartbeat is due
    let mut tick = tokio::time::interval(TICK);
    loop {
        tick.tick().await;
        let mut dials: Vec<([u8; 32], u8)> = Vec::new();
        let mut sends: Vec<(Connection, Bytes)> = Vec::new();
        let mut pictures: Vec<(Connection, Bytes)> = Vec::new();
        {
            let mut g = shared.lock();
            if g.closing {
                break;
            }
            let now = Instant::now();
            let (seq, state) = (g.seq, encode_state(g.seq, &g.presence, &g.profile));
            let (pseq, picture) = (g.picture_seq, if g.picture_seq != 0 { Some(encode_picture(&g.picture)) } else { None });
            for f in g.friends.iter_mut() {
                match &f.conn {
                    Some((_, c)) => {
                        if let Some(p) = &picture {
                            if f.picture_sent != pseq && f.state == FriendState::Online {
                                f.picture_sent = pseq;
                                pictures.push((c.clone(), p.clone()));
                            }
                        }
                        if f.sent_seq != seq || f.sent_at.map(|t| now.duration_since(t) >= HEARTBEAT).unwrap_or(true) {
                            f.sent_seq = seq;
                            f.sent_at = Some(now);
                            sends.push((c.clone(), state.clone()));
                        }
                    }
                    None => {
                        if !f.dialing && now >= f.next_dial {
                            f.dialing = true;
                            dials.push((f.id, f.hint));
                        }
                    }
                }
            }
        }
        for (c, d) in sends {
            let _ = c.send_datagram(d);
        }
        for (c, p) in pictures {
            tokio::spawn(send_picture(c, p));
        }
        for (id, hint) in dials {
            tokio::spawn(dial(shared.clone(), cfg.clone(), ep.clone(), id, hint));
        }
    }
}

fn friend_mut<'a>(g: &'a mut Inner, id: &[u8; 32]) -> Option<&'a mut Friend> {
    g.friends.iter_mut().find(|f| &f.id == id)
}

/// After a failed dial / a lost connection: the next dial after the back-off.
fn schedule_retry(g: &mut Inner, id: &[u8; 32], state: FriendState, reason: i32) {
    let (min, max, pending) = (g.retry_min_ms, g.retry_max_ms, g.pending_ms);
    if let Some(f) = friend_mut(g, id) {
        f.dialing = false;
        let wait = if state == FriendState::Pending {
            pending
        } else {
            f.backoff_ms = if f.backoff_ms == 0 { min } else { (f.backoff_ms * 2).min(max) };
            f.backoff_ms
        };
        f.next_dial = Instant::now() + Duration::from_millis(wait);
        f.set_state(state, reason);
    }
}

async fn dial(shared: Arc<Shared>, cfg: Config, ep: Endpoint, id: [u8; 32], hint: u8) {
    let Ok(pk) = PublicKey::from_bytes(&id) else { return };
    let mut addr = EndpointAddr::new(pk);
    if hint == HINT_CUSTOM {
        if let Some(u) = &cfg.relay {
            addr = addr.with_relay_url(u.clone());
        }
    } else if let Some(u) = n0_relay(hint) {
        addr = addr.with_relay_url(u);
    }
    let r = tokio::time::timeout(CONNECT_TIMEOUT, ep.connect(addr, ALPN)).await;
    match r {
        Ok(Ok(conn)) => install(shared, conn, true),
        Ok(Err(_)) => schedule_retry(&mut shared.lock(), &id, FriendState::Offline, err::CONNECT_FAILED),
        Err(_) => schedule_retry(&mut shared.lock(), &id, FriendState::Offline, err::TIMEOUT),
    }
}

/// A connection with a handshake done, dialed by this side or accepted: kept when its remote is in the list (and it is the
/// pair's one connection), else closed.
fn install(shared: Arc<Shared>, conn: Connection, dialed: bool) {
    let remote = *conn.remote_id().as_bytes();
    let token;
    {
        let mut g = shared.lock();
        if g.closing {
            conn.close(varint(close::BYE), b"bye");
            return;
        }
        let my_id = g.my_id;
        token = g.next_token;
        g.next_token += 1;
        let Some(f) = friend_mut(&mut g, &remote) else {
            drop(g);
            conn.close(varint(close::NOT_ADDED), b"not in the list");
            let mut g = shared.lock();
            g.refused = g.refused.wrapping_add(1);
            if !g.incoming.contains(&remote) && g.incoming.len() < MAX_INCOMING {
                g.incoming.push(remote);
            }
            g.updates = g.updates.wrapping_add(1);
            return;
        };
        // the pair's canonical connection: the one the smaller endpoint id dialed
        let canonical = dialed == (my_id < remote);
        if let Some((_, old)) = &f.conn {
            if !canonical {
                if dialed {
                    f.dialing = false;
                }
                drop(g);
                conn.close(varint(close::DUPLICATE), b"duplicate");
                return;
            }
            old.close(varint(close::DUPLICATE), b"duplicate");
        }
        f.conn = Some((token, conn.clone()));
        f.dialing = false;
        f.backoff_ms = 0;
        f.connections = f.connections.wrapping_add(1);
        f.sent_seq = 0;
        f.sent_at = None;
        f.picture_sent = 0;
        if f.state != FriendState::Online {
            f.set_state(FriendState::Connecting, 0);
        }
    }
    // the friend's state messages
    {
        let (s, c) = (shared.clone(), conn.clone());
        tokio::spawn(async move {
            while let Ok(d) = c.read_datagram().await {
                let Some((_seq, presence, profile)) = decode_state(&d) else {
                    c.close(varint(close::BAD), b"bad message");
                    break;
                };
                let mut g = s.lock();
                let Some(f) = friend_mut(&mut g, &remote) else { break };
                if f.conn.as_ref().map(|(t, _)| *t) != Some(token) {
                    break;
                }
                let changed = f.presence != presence || f.profile != profile || f.state != FriendState::Online;
                if changed {
                    f.presence = presence;
                    f.profile = profile;
                    f.set_state(FriendState::Online, 0);
                }
            }
        });
    }
    // 0225: the friend's pictures (each on its own stream; anything else on a stream is dropped, the connection kept)
    {
        let (s, c) = (shared.clone(), conn.clone());
        tokio::spawn(async move {
            while let Ok(mut r) = c.accept_uni().await {
                let s2 = s.clone();
                tokio::spawn(async move {
                    let Ok(Ok(d)) = tokio::time::timeout(PICTURE_TIMEOUT, r.read_to_end(MAX_PICTURE + 9)).await else { return };
                    let Some(p) = decode_picture(&d) else { return };
                    let mut g = s2.lock();
                    let Some(f) = friend_mut(&mut g, &remote) else { return };
                    if f.conn.as_ref().map(|(t, _)| *t) != Some(token) {
                        return;
                    }
                    if f.picture != p || f.picture_updates == 0 {
                        f.picture = p;
                        f.picture_updates = f.picture_updates.wrapping_add(1);
                        f.updates = f.updates.wrapping_add(1);
                    }
                });
            }
        });
    }
    // its end
    tokio::spawn(async move {
        let reason = conn.closed().await;
        let mut g = shared.lock();
        let Some(f) = friend_mut(&mut g, &remote) else { return };
        if f.conn.as_ref().map(|(t, _)| *t) != Some(token) {
            return; // replaced by the pair's other connection, or this side removed the friend
        }
        f.conn = None;
        let code = match &reason {
            ConnectionError::ApplicationClosed(a) => u64::from(a.error_code) as i32,
            ConnectionError::LocallyClosed => 0,
            _ => err::CONNECTION_LOST,
        };
        if g.closing {
            return;
        }
        match code as u32 {
            close::NOT_ADDED | close::REMOVED => schedule_retry(&mut g, &remote, FriendState::Pending, code),
            close::DUPLICATE => {
                // the other side kept the pair's other connection (it comes, or is there already on their side): ask again soon
                if let Some(f) = friend_mut(&mut g, &remote) {
                    f.dialing = false;
                    f.next_dial = Instant::now() + Duration::from_millis(500);
                }
            }
            _ => {
                if let Some(f) = friend_mut(&mut g, &remote) {
                    f.backoff_ms = 0;
                }
                schedule_retry(&mut g, &remote, FriendState::Offline, code)
            }
        }
    });
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn picture_stream_roundtrip() {
        let p: Vec<u8> = (0..5000u32).map(|i| (i * 7) as u8).collect();
        let b = encode_picture(&p);
        assert_eq!(&b[..5], b"S4FI\x01");
        assert_eq!(decode_picture(&b).unwrap(), p);
        assert_eq!(decode_picture(&encode_picture(&[])).unwrap(), Vec::<u8>::new());
        let mut bad = b.to_vec();
        bad.pop();
        assert!(decode_picture(&bad).is_none());
        bad = b.to_vec();
        bad[4] = 2;
        assert!(decode_picture(&bad).is_none());
        assert!(decode_picture(&encode_picture(&vec![0u8; MAX_PICTURE + 1])).is_none());
    }

    #[test]
    fn state_message_roundtrip() {
        let d = encode_state(7, b"pres", b"profile bytes");
        assert_eq!(decode_state(&d), Some((7, b"pres".to_vec(), b"profile bytes".to_vec())));
        assert_eq!(decode_state(&d[..d.len() - 1]), None);
        let mut bad = d.to_vec();
        bad[0] = b'X';
        assert_eq!(decode_state(&bad), None);
        let big = encode_state(1, &[0u8; MAX_PRESENCE], &[0u8; MAX_PROFILE]);
        assert!(decode_state(&big).is_some());
        assert!(big.len() <= 13 + MAX_PRESENCE + MAX_PROFILE);
    }

    #[test]
    fn codes_for_keys() {
        let s = new_secret();
        let c = code_for_secret(&s, false);
        assert_eq!(check_friend_code(&c), err::OK);
        assert_eq!(code_for_secret(&s, false), c, "the same key always gives the same code");
        assert_ne!(code_for_secret(&new_secret(), false), c);
        let (hint, id) = code::decode_friend(&c).unwrap();
        assert_eq!(hint, HINT_NONE);
        assert_eq!(&id, SecretKey::from_bytes(&s).public().as_bytes());
        assert_eq!(code::decode_friend(&code_for_secret(&s, true)).unwrap().0, HINT_CUSTOM);
    }
}
