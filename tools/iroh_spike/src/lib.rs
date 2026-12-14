//! smash4_iroh: a small C API over iroh (QUIC peer-to-peer) for Smash 4 netplay.
//!
//! One `Net` object runs its own tokio runtime on two worker threads. The game thread only calls
//! the non-blocking functions below (status, send, receive); everything that waits (binding,
//! reaching a relay, hole-punching, accepting) happens on the runtime.
//!
//! Each room (each `host()` call) binds a new endpoint with a fresh secret key, so the endpoint id in
//! a code is used for one room only, and the room nonce is checked too (as part of the ALPN), so an
//! old code can't join a later room. Nothing here logs or returns an IP address.

pub mod code;
mod ffi;
pub mod friends;

use std::{
    collections::VecDeque,
    sync::{Arc, Mutex},
    time::{Duration, Instant},
};

use bytes::Bytes;
use iroh::{
    address_lookup::{AddrFilter, DnsAddressLookup, PkarrPublisher, PkarrResolver},
    defaults::prod,
    endpoint::{presets, Connection, ConnectionError, PortmapperConfig, SendDatagramError},
    Endpoint, EndpointAddr, PublicKey, RelayMode, RelayUrl, SecretKey,
};

pub use code::{CodeError, Invite};

/// Error / result codes (also in smash4_iroh.h).
pub mod err {
    pub const OK: i32 = 0;
    pub const PENDING: i32 = 1;
    pub const INVALID_ARG: i32 = -1;
    pub const BAD_STATE: i32 = -2;
    pub const CODE_LENGTH: i32 = -3;
    pub const CODE_CHAR: i32 = -4;
    pub const CODE_CHECKSUM: i32 = -5;
    pub const CODE_VERSION: i32 = -6;
    pub const NOT_CONNECTED: i32 = -7;
    pub const TOO_BIG: i32 = -8;
    pub const BUFFER_SMALL: i32 = -9;
    pub const BIND_FAILED: i32 = -10;
    pub const CONNECT_FAILED: i32 = -11;
    pub const ROOM_GONE: i32 = -12;
    pub const TIMEOUT: i32 = -13;
    pub const PEER_CLOSED: i32 = -14;
    pub const CONNECTION_LOST: i32 = -15;
    pub const RELAY_MISMATCH: i32 = -16;
    pub const RUNTIME: i32 = -17;
    /// 0213: a room invite code where a Friend Code is wanted
    pub const NOT_FRIEND_CODE: i32 = -18;
    /// 0213: the friends service: this code is this player's own
    pub const OWN_CODE: i32 = -19;
    /// 0213: the friends service: the list is full (friends::MAX_FRIENDS)
    pub const LIST_FULL: i32 = -20;

    pub fn text(code: i32) -> &'static str {
        match code {
            OK => "ok",
            PENDING => "not ready yet",
            INVALID_ARG => "invalid argument",
            BAD_STATE => "not possible in the current state",
            CODE_LENGTH => "the code has the wrong length (60 letters / digits)",
            CODE_CHAR => "the code has a character that can't be in a code",
            CODE_CHECKSUM => "the code has a typo (checksum mismatch)",
            CODE_VERSION => "the code was made by a different version",
            NOT_CONNECTED => "not connected",
            TOO_BIG => "datagram too large for the current path",
            BUFFER_SMALL => "receive buffer too small",
            BIND_FAILED => "could not open the network endpoint",
            CONNECT_FAILED => "could not reach the host",
            ROOM_GONE => "that room is closed (old code or the host made a new room)",
            TIMEOUT => "timed out reaching the host (room closed, host offline, or no route)",
            PEER_CLOSED => "the other player closed the connection",
            CONNECTION_LOST => "connection lost",
            RELAY_MISMATCH => "the code needs the same relay setting as the host",
            RUNTIME => "could not start the network thread",
            NOT_FRIEND_CODE => "that's a room invite code, not a Friend Code",
            OWN_CODE => "that's your own Friend Code",
            LIST_FULL => "the friend list is full",
            _ => "unknown error",
        }
    }
}

pub mod flags {
    /// Use only relay paths (no direct UDP): testing / worst case.
    pub const FORCE_RELAY: u32 = 1;
    /// Publish nothing to n0's DNS and look nothing up: the code's relay hint is the only route.
    pub const NO_DISCOVERY: u32 = 2;
    /// Don't ask the local router for a port mapping (UPnP / NAT-PMP / PCP).
    pub const NO_PORTMAP: u32 = 4;
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(i32)]
pub enum State {
    Idle = 0,
    /// Host: binding and reaching the relay; the code isn't ready.
    Starting = 1,
    /// Host: the code is ready, waiting for the guest.
    Waiting = 2,
    /// Guest: dialing.
    Connecting = 3,
    Connected = 4,
    /// The connection ended (see `error`).
    Closed = 5,
    /// Couldn't start or connect (see `error`).
    Failed = 6,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(i32)]
pub enum PathKind {
    None = 0,
    Relay = 1,
    Direct = 2,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(i32)]
pub enum Role {
    None = 0,
    Host = 1,
    Guest = 2,
}

/// A snapshot for the game / test program. Mirrors `S4iStatus` in the header.
#[derive(Debug, Clone, Copy, Default)]
#[repr(C)]
pub struct Status {
    pub state: i32,
    pub role: i32,
    pub path: i32,
    pub rtt_us: i32,
    pub max_datagram: i32,
    pub ever_direct: i32,
    pub ms_to_direct: i32,
    pub ms_connected: i32,
    pub num_paths: i32,
    pub path_switches: i32,
    pub first_path: i32,
    pub reserved: i32,
    pub error: i32,
    pub relay_hint: i32,
    pub sent: u64,
    pub received: u64,
    pub dropped_rx: u64,
    pub send_errors: u64,
    pub quic_lost_packets: u64,
}

const _: () = assert!(std::mem::size_of::<Status>() == 96);

/// Which relay the code points at. Index 1..4 are n0's public relays, 5 is a custom relay that both
/// sides configure the same way.
pub const HINT_NONE: u8 = 0;
pub const HINT_CUSTOM: u8 = 5;

pub(crate) fn n0_relay(hint: u8) -> Option<RelayUrl> {
    let host = match hint {
        1 => prod::NA_EAST_RELAY_HOSTNAME,
        2 => prod::NA_WEST_RELAY_HOSTNAME,
        3 => prod::EU_RELAY_HOSTNAME,
        4 => prod::AP_RELAY_HOSTNAME,
        _ => return None,
    };
    format!("https://{host}").parse().ok()
}

fn relay_host(u: &RelayUrl) -> String {
    u.host_str().unwrap_or("").trim_end_matches('.').to_ascii_lowercase()
}

fn hint_for(home: Option<&RelayUrl>, custom: Option<&RelayUrl>) -> u8 {
    let Some(home) = home else { return HINT_NONE };
    if let Some(c) = custom {
        if relay_host(c) == relay_host(home) && c.port() == home.port() {
            return HINT_CUSTOM;
        }
    }
    (1..=4)
        .find(|&h| n0_relay(h).map(|u| relay_host(&u) == relay_host(home)).unwrap_or(false))
        .unwrap_or(HINT_NONE)
}

/// The QUIC application protocol id. The room nonce is part of it, so a guest with an old code fails
/// the handshake.
pub fn alpn_for(nonce: u32) -> Vec<u8> {
    format!("smash4-iroh/1/{nonce:05x}").into_bytes()
}

const RX_QUEUE_MAX: usize = 4096;
const CONNECT_TIMEOUT: Duration = Duration::from_secs(30);
const ONLINE_TIMEOUT: Duration = Duration::from_secs(10);

#[derive(Default)]
struct Inner {
    generation: u64,
    state: Option<State>,
    role: Option<Role>,
    error: i32,
    code: Option<String>,
    relay_hint: u8,
    endpoint: Option<Endpoint>,
    conn: Option<Connection>,
    connected_at: Option<Instant>,
    first_direct_ms: Option<u32>,
    first_path: Option<PathKind>,
    last_path: Option<PathKind>,
    path_switches: u32,
    rx: VecDeque<Bytes>,
    sent: u64,
    received: u64,
    dropped_rx: u64,
    send_errors: u64,
    /// Mesh mode (`max_peers` > 1, docs/rollback-4p.md): every connection of this endpoint, accepted or dialed, by index (stable for
    /// the room: a closed one keeps its place).
    peers: Vec<Peer>,
}

/// One connection of a mesh-mode endpoint (patch 0173: up to 4 players, every PC connected to every other).
#[derive(Default)]
struct Peer {
    conn: Option<Connection>,
    state: Option<State>,
    error: i32,
    /// this side dialed it (`dial`); else the room accepted it
    dialed: bool,
    relay_hint: u8,
    connected_at: Option<Instant>,
    first_direct_ms: Option<u32>,
    first_path: Option<PathKind>,
    last_path: Option<PathKind>,
    path_switches: u32,
    rx: VecDeque<Bytes>,
    sent: u64,
    received: u64,
    dropped_rx: u64,
    send_errors: u64,
}

impl Peer {
    fn active(&self) -> bool {
        matches!(self.state, Some(State::Connecting) | Some(State::Connected))
    }
}

/// The most connections one endpoint takes in mesh mode.
pub const MAX_PEERS: usize = 8;

struct Shared {
    inner: Mutex<Inner>,
    /// 1: one guest per room (0162's rooms); more: mesh mode (`set_max_peers`)
    max_peers: std::sync::atomic::AtomicUsize,
}

impl Shared {
    fn lock(&self) -> std::sync::MutexGuard<'_, Inner> {
        self.inner.lock().unwrap_or_else(|p| p.into_inner())
    }
    /// Runs `f` only if the room / join generation is still `gen`.
    fn with_gen(&self, gen: u64, f: impl FnOnce(&mut Inner)) -> bool {
        let mut g = self.lock();
        if g.generation != gen {
            return false;
        }
        f(&mut g);
        true
    }
    fn fail(&self, gen: u64, code: i32) {
        self.with_gen(gen, |g| {
            g.state = Some(State::Failed);
            g.error = code;
        });
    }
}

#[derive(Clone)]
struct Config {
    relay: Option<RelayUrl>,
    flags: u32,
}

/// One network object: a runtime plus at most one room or join at a time.
pub struct Net {
    rt: Option<tokio::runtime::Runtime>,
    cfg: Config,
    shared: Arc<Shared>,
}

impl Net {
    /// `relay`: `None` for n0's public relays, or a relay URL (both players must use the same one).
    pub fn new(relay: Option<&str>, flags: u32) -> Result<Net, i32> {
        let relay = match relay {
            Some(s) if !s.trim().is_empty() => Some(s.trim().parse::<RelayUrl>().map_err(|_| err::INVALID_ARG)?),
            _ => None,
        };
        let rt = tokio::runtime::Builder::new_multi_thread()
            .worker_threads(2)
            .thread_name("smash4-iroh")
            .enable_all()
            .build()
            .map_err(|_| err::RUNTIME)?;
        Ok(Net {
            rt: Some(rt),
            cfg: Config { relay, flags },
            shared: Arc::new(Shared { inner: Mutex::new(Inner::default()), max_peers: std::sync::atomic::AtomicUsize::new(1) }),
        })
    }

    fn rt(&self) -> &tokio::runtime::Runtime {
        self.rt.as_ref().expect("runtime")
    }

    /// Ends the current room / connection (if any) without blocking and starts a new generation.
    fn reset(&self) -> u64 {
        let (old_ep, old_conn, old_peers, gen) = {
            let mut g = self.shared.lock();
            let gen = g.generation + 1;
            let old_ep = g.endpoint.take();
            let old_conn = g.conn.take();
            let old_peers: Vec<Connection> = g.peers.iter_mut().filter_map(|p| p.conn.take()).collect();
            *g = Inner { generation: gen, ..Inner::default() };
            (old_ep, old_conn, old_peers, gen)
        };
        if let Some(c) = old_conn {
            c.close(0u32.into(), b"room closed");
        }
        for c in old_peers {
            c.close(0u32.into(), b"room closed");
        }
        if let Some(ep) = old_ep {
            self.rt().spawn(async move { ep.close().await });
        }
        gen
    }

    /// Opens a new room: a fresh endpoint key and nonce. Poll `code()` for the invite code.
    pub fn host(&self) -> i32 {
        let gen = self.reset();
        let nonce = rand::random::<u32>() & code::NONCE_MASK;
        self.shared.with_gen(gen, |g| {
            g.state = Some(State::Starting);
            g.role = Some(Role::Host);
        });
        let shared = self.shared.clone();
        let cfg = self.cfg.clone();
        let mesh = self.mesh();
        self.rt().spawn(run_host(shared, cfg, gen, nonce, mesh));
        err::OK
    }

    /// 0173: how many connections the room takes (1 - 8; before `host`). 1 (the default): one guest per room, as 0162. More: mesh mode:
    /// the room accepts up to `n` connections and `dial` adds outgoing ones on the same endpoint (every PC of a 3 - 4 player room
    /// opens its own room and dials the others' codes, which the host hands out); each connection has its own index, queue and status.
    pub fn set_max_peers(&self, n: i32) -> i32 {
        if n < 1 || n as usize > MAX_PEERS {
            return err::INVALID_ARG;
        }
        self.shared.max_peers.store(n as usize, std::sync::atomic::Ordering::SeqCst);
        err::OK
    }

    fn mesh(&self) -> bool {
        self.shared.max_peers.load(std::sync::atomic::Ordering::SeqCst) > 1
    }

    /// 0173 (mesh mode, a room open with `host`): connects to another endpoint's code on this endpoint. Returns the new connection's index
    /// at once (watch `peer_status`), or an error (a code error, BAD_STATE: not in mesh mode / no room, or the room's connections full).
    pub fn dial(&self, code_text: &str) -> i32 {
        if !self.mesh() {
            return err::BAD_STATE;
        }
        let invite = match code::decode(code_text) {
            Ok(i) => i,
            Err(e) => return code_error(e),
        };
        if invite.relay_hint == HINT_CUSTOM && self.cfg.relay.is_none() {
            return err::RELAY_MISMATCH;
        }
        let Ok(id) = PublicKey::from_bytes(&invite.endpoint_id) else {
            return err::CODE_CHECKSUM;
        };
        let max = self.shared.max_peers.load(std::sync::atomic::Ordering::SeqCst);
        let (gen, idx) = {
            let mut g = self.shared.lock();
            if g.role != Some(Role::Host) || matches!(g.state, Some(State::Failed) | Some(State::Closed) | None) {
                return err::BAD_STATE;
            }
            if g.peers.iter().filter(|p| p.active()).count() >= max {
                return err::BAD_STATE;
            }
            g.peers.push(Peer {
                state: Some(State::Connecting),
                dialed: true,
                relay_hint: invite.relay_hint,
                ..Peer::default()
            });
            (g.generation, g.peers.len() - 1)
        };
        let shared = self.shared.clone();
        let cfg = self.cfg.clone();
        self.rt().spawn(run_dial(shared, cfg, gen, idx, invite, id));
        idx as i32
    }

    /// 0173: the connections made or being made (mesh mode; 0 otherwise).
    pub fn peer_count(&self) -> i32 {
        self.shared.lock().peers.len() as i32
    }

    /// 0173: sends one datagram on connection `peer` (mesh mode).
    pub fn send_to(&self, peer: i32, data: &[u8]) -> i32 {
        let conn = {
            let g = self.shared.lock();
            match g.peers.get(peer.max(0) as usize) {
                Some(p) if peer >= 0 && p.state == Some(State::Connected) && p.conn.is_some() => p.conn.clone().expect("conn"),
                Some(_) if peer >= 0 => return err::NOT_CONNECTED,
                _ => return err::INVALID_ARG,
            }
        };
        let r = conn.send_datagram(Bytes::copy_from_slice(data));
        let mut g = self.shared.lock();
        let Some(p) = g.peers.get_mut(peer as usize) else { return err::INVALID_ARG };
        match r {
            Ok(()) => {
                p.sent += 1;
                err::OK
            }
            Err(SendDatagramError::TooLarge) => {
                p.send_errors += 1;
                err::TOO_BIG
            }
            Err(_) => {
                p.send_errors += 1;
                err::NOT_CONNECTED
            }
        }
    }

    /// 0173: pops one datagram connection `peer` received. `Ok(0)` when none is waiting.
    pub fn recv_from(&self, peer: i32, buf: &mut [u8]) -> Result<usize, i32> {
        let mut g = self.shared.lock();
        if peer < 0 {
            return Err(err::INVALID_ARG);
        }
        let Some(p) = g.peers.get_mut(peer as usize) else { return Err(err::INVALID_ARG) };
        let Some(front) = p.rx.front() else { return Ok(0) };
        if front.len() > buf.len() {
            return Err(err::BUFFER_SMALL);
        }
        let d = p.rx.pop_front().expect("front");
        buf[..d.len()].copy_from_slice(&d);
        Ok(d.len())
    }

    /// 0173: connection `peer`'s status (role: HOST when the room accepted it, GUEST when this side dialed it).
    pub fn peer_status(&self, peer: i32) -> Result<Status, i32> {
        let mut g = self.shared.lock();
        if peer < 0 || peer as usize >= g.peers.len() {
            return Err(err::INVALID_ARG);
        }
        let p = &mut g.peers[peer as usize];
        let mut s = Status {
            state: p.state.unwrap_or(State::Idle) as i32,
            role: if p.dialed { Role::Guest } else { Role::Host } as i32,
            rtt_us: -1,
            ms_to_direct: -1,
            ms_connected: -1,
            error: p.error,
            relay_hint: p.relay_hint as i32,
            sent: p.sent,
            received: p.received,
            dropped_rx: p.dropped_rx,
            send_errors: p.send_errors,
            ..Status::default()
        };
        if let Some(conn) = p.conn.clone() {
            let (kind, rtt, n) = selected_path(&conn);
            note_peer_path(p, kind);
            s.path = kind as i32;
            s.rtt_us = rtt.map(|d| d.as_micros().min(i32::MAX as u128) as i32).unwrap_or(-1);
            s.num_paths = n as i32;
            s.max_datagram = conn.max_datagram_size().unwrap_or(0) as i32;
            s.quic_lost_packets = conn.stats().lost_packets;
            if let Some(t) = p.connected_at {
                s.ms_connected = t.elapsed().as_millis().min(i32::MAX as u128) as i32;
            }
        }
        s.ever_direct = p.first_direct_ms.is_some() as i32;
        s.ms_to_direct = p.first_direct_ms.map(|v| v as i32).unwrap_or(-1);
        s.path_switches = p.path_switches as i32;
        s.first_path = p.first_path.unwrap_or(PathKind::None) as i32;
        Ok(s)
    }

    /// Returns the invite code once the room is ready (`Err(PENDING)` until then).
    pub fn code(&self) -> Result<String, i32> {
        let g = self.shared.lock();
        if let Some(c) = &g.code {
            return Ok(c.clone());
        }
        match g.state {
            Some(State::Starting) => Err(err::PENDING),
            Some(State::Failed) => Err(g.error),
            _ => Err(err::BAD_STATE),
        }
    }

    /// Starts connecting to the room in `code`. Returns at once; watch `status()`.
    pub fn join(&self, code_text: &str) -> i32 {
        let invite = match code::decode(code_text) {
            Ok(i) => i,
            Err(e) => return code_error(e),
        };
        if invite.relay_hint == HINT_CUSTOM && self.cfg.relay.is_none() {
            return err::RELAY_MISMATCH;
        }
        let Ok(id) = PublicKey::from_bytes(&invite.endpoint_id) else {
            return err::CODE_CHECKSUM;
        };
        let gen = self.reset();
        self.shared.with_gen(gen, |g| {
            g.state = Some(State::Connecting);
            g.role = Some(Role::Guest);
            g.relay_hint = invite.relay_hint;
        });
        let shared = self.shared.clone();
        let cfg = self.cfg.clone();
        self.rt().spawn(run_guest(shared, cfg, gen, invite, id));
        err::OK
    }

    /// Sends one unreliable datagram. Never blocks.
    pub fn send(&self, data: &[u8]) -> i32 {
        let conn = {
            let g = self.shared.lock();
            match (&g.conn, g.state) {
                (Some(c), Some(State::Connected)) => c.clone(),
                _ => return err::NOT_CONNECTED,
            }
        };
        let r = conn.send_datagram(Bytes::copy_from_slice(data));
        let mut g = self.shared.lock();
        match r {
            Ok(()) => {
                g.sent += 1;
                err::OK
            }
            Err(SendDatagramError::TooLarge) => {
                g.send_errors += 1;
                err::TOO_BIG
            }
            Err(_) => {
                g.send_errors += 1;
                err::NOT_CONNECTED
            }
        }
    }

    /// Pops one received datagram into `buf`. `Ok(0)` when none is waiting. Never blocks.
    pub fn recv(&self, buf: &mut [u8]) -> Result<usize, i32> {
        let mut g = self.shared.lock();
        let Some(front) = g.rx.front() else { return Ok(0) };
        if front.len() > buf.len() {
            return Err(err::BUFFER_SMALL);
        }
        let d = g.rx.pop_front().expect("front");
        buf[..d.len()].copy_from_slice(&d);
        Ok(d.len())
    }

    pub fn status(&self) -> Status {
        let mut g = self.shared.lock();
        let mut s = Status {
            state: g.state.unwrap_or(State::Idle) as i32,
            role: g.role.unwrap_or(Role::None) as i32,
            rtt_us: -1,
            ms_to_direct: -1,
            ms_connected: -1,
            error: g.error,
            relay_hint: g.relay_hint as i32,
            sent: g.sent,
            received: g.received,
            dropped_rx: g.dropped_rx,
            send_errors: g.send_errors,
            ..Status::default()
        };
        if let Some(conn) = g.conn.clone() {
            let (kind, rtt, n) = selected_path(&conn);
            note_path(&mut g, kind);
            s.path = kind as i32;
            s.rtt_us = rtt.map(|d| d.as_micros().min(i32::MAX as u128) as i32).unwrap_or(-1);
            s.num_paths = n as i32;
            s.max_datagram = conn.max_datagram_size().unwrap_or(0) as i32;
            s.quic_lost_packets = conn.stats().lost_packets;
            if let Some(t) = g.connected_at {
                s.ms_connected = t.elapsed().as_millis().min(i32::MAX as u128) as i32;
            }
        }
        s.ever_direct = g.first_direct_ms.is_some() as i32;
        s.ms_to_direct = g.first_direct_ms.map(|v| v as i32).unwrap_or(-1);
        s.path_switches = g.path_switches as i32;
        s.first_path = g.first_path.unwrap_or(PathKind::None) as i32;
        s
    }

    /// Closes the room / connection and stops the runtime. Blocks for at most about half a second
    /// (so the other side gets a clean "closed" instead of a time-out).
    pub fn close(mut self) {
        let (ep, conn, peers) = {
            let mut g = self.shared.lock();
            g.generation += 1;
            g.state = Some(State::Closed);
            let peers: Vec<Connection> = g.peers.iter_mut().filter_map(|p| p.conn.take()).collect();
            (g.endpoint.take(), g.conn.take(), peers)
        };
        if let Some(c) = conn {
            c.close(0u32.into(), b"bye");
        }
        for c in peers {
            c.close(0u32.into(), b"bye");
        }
        if let Some(rt) = self.rt.take() {
            if let Some(ep) = ep {
                let _ = rt.block_on(async { tokio::time::timeout(Duration::from_millis(400), ep.close()).await });
            }
            rt.shutdown_timeout(Duration::from_millis(100));
        }
    }
}

impl Drop for Net {
    fn drop(&mut self) {
        if let Some(rt) = self.rt.take() {
            rt.shutdown_background();
        }
    }
}

pub(crate) fn code_error(e: CodeError) -> i32 {
    match e {
        CodeError::Length => err::CODE_LENGTH,
        CodeError::Character => err::CODE_CHAR,
        CodeError::Checksum => err::CODE_CHECKSUM,
        CodeError::Version => err::CODE_VERSION,
        CodeError::NotFriendCode => err::NOT_FRIEND_CODE,
    }
}

/// Checks a code without connecting (for a UI's "paste code" box).
pub fn check_code(text: &str) -> i32 {
    match code::decode(text) {
        Ok(inv) if PublicKey::from_bytes(&inv.endpoint_id).is_ok() => err::OK,
        Ok(_) => err::CODE_CHECKSUM,
        Err(e) => code_error(e),
    }
}

fn selected_path(conn: &Connection) -> (PathKind, Option<Duration>, usize) {
    let paths = conn.paths();
    let mut kind = PathKind::None;
    let mut rtt = None;
    let mut n = 0;
    for p in paths.iter() {
        n += 1;
        if p.is_selected() {
            kind = if p.is_ip() { PathKind::Direct } else { PathKind::Relay };
            rtt = Some(p.rtt());
        }
    }
    (kind, rtt, n)
}

fn note_path(g: &mut Inner, kind: PathKind) {
    if kind == PathKind::None {
        return;
    }
    if g.first_path.is_none() {
        g.first_path = Some(kind);
    }
    if g.last_path.is_some() && g.last_path != Some(kind) {
        g.path_switches += 1;
    }
    g.last_path = Some(kind);
    if kind == PathKind::Direct && g.first_direct_ms.is_none() {
        let ms = g.connected_at.map(|t| t.elapsed().as_millis() as u32).unwrap_or(0);
        g.first_direct_ms = Some(ms);
    }
}

fn note_peer_path(p: &mut Peer, kind: PathKind) {
    if kind == PathKind::None {
        return;
    }
    if p.first_path.is_none() {
        p.first_path = Some(kind);
    }
    if p.last_path.is_some() && p.last_path != Some(kind) {
        p.path_switches += 1;
    }
    p.last_path = Some(kind);
    if kind == PathKind::Direct && p.first_direct_ms.is_none() {
        let ms = p.connected_at.map(|t| t.elapsed().as_millis() as u32).unwrap_or(0);
        p.first_direct_ms = Some(ms);
    }
}

async fn bind(cfg: &Config, host_alpn: Option<Vec<u8>>, mesh: bool) -> Result<Endpoint, i32> {
    let mut b = Endpoint::builder(presets::Minimal).secret_key(SecretKey::generate());
    b = b.relay_mode(match &cfg.relay {
        Some(u) => RelayMode::custom([u.clone()]),
        None => RelayMode::Default,
    });
    if cfg.flags & flags::FORCE_RELAY != 0 {
        b = b.clear_ip_transports();
    }
    if cfg.flags & flags::NO_PORTMAP != 0 {
        b = b.portmapper_config(PortmapperConfig::Disabled);
    }
    if cfg.flags & flags::NO_DISCOVERY == 0 {
        // Only the relay URL is ever published (no IP addresses): iroh's default for the pkarr
        // publisher, set again here on the builder so a future default can't change it.
        b = b.addr_filter(AddrFilter::relay_only());
        if host_alpn.is_some() {
            b = b.address_lookup(PkarrPublisher::n0_dns());
            if mesh {
                // 0173: a mesh endpoint also dials (the other players' codes): it looks keys up as a guest does
                b = b.address_lookup(PkarrResolver::n0_dns()).address_lookup(DnsAddressLookup::n0_dns());
            }
        } else {
            b = b.address_lookup(PkarrResolver::n0_dns()).address_lookup(DnsAddressLookup::n0_dns());
        }
    }
    if let Some(a) = host_alpn {
        b = b.alpns(vec![a]);
    }
    b.bind().await.map_err(|_| err::BIND_FAILED)
}

async fn run_host(shared: Arc<Shared>, cfg: Config, gen: u64, nonce: u32, mesh: bool) {
    let alpn = alpn_for(nonce);
    let ep = match bind(&cfg, Some(alpn.clone()), mesh).await {
        Ok(ep) => ep,
        Err(e) => return shared.fail(gen, e),
    };
    if !shared.with_gen(gen, |g| g.endpoint = Some(ep.clone())) {
        ep.close().await;
        return;
    }
    // Wait for the home relay so the code can name it. Without one (offline / blocked), the code
    // has no relay hint and the guest relies on discovery or a direct route.
    let _ = tokio::time::timeout(ONLINE_TIMEOUT, ep.online()).await;
    let addr = ep.addr();
    let hint = hint_for(addr.relay_urls().next(), cfg.relay.as_ref());
    let code = code::encode(&Invite { relay_hint: hint, nonce, endpoint_id: *ep.id().as_bytes() });
    if !shared.with_gen(gen, |g| {
        g.code = Some(code);
        g.relay_hint = hint;
        g.state = Some(State::Waiting);
    }) {
        return;
    }
    // Accept one guest; refuse everyone else for the rest of the room (0173: mesh mode, up to max_peers connections in all).
    while let Some(incoming) = ep.accept().await {
        let busy = {
            let g = shared.lock();
            let max = shared.max_peers.load(std::sync::atomic::Ordering::SeqCst);
            g.generation != gen || if mesh { g.peers.iter().filter(|p| p.active()).count() >= max } else { g.conn.is_some() }
        };
        if busy {
            incoming.refuse();
            continue;
        }
        let shared2 = shared.clone();
        let alpn2 = alpn.clone();
        tokio::spawn(async move {
            let Ok(Ok(conn)) = tokio::time::timeout(CONNECT_TIMEOUT, std::future::IntoFuture::into_future(incoming)).await else {
                return;
            };
            if conn.alpn() != alpn2.as_slice() {
                conn.close(1u32.into(), b"wrong room");
                return;
            }
            if mesh {
                on_peer_connected(shared2, gen, None, conn);
            } else {
                on_connected(shared2, gen, conn);
            }
        });
    }
}

async fn run_guest(shared: Arc<Shared>, cfg: Config, gen: u64, invite: Invite, id: PublicKey) {
    let ep = match bind(&cfg, None, false).await {
        Ok(ep) => ep,
        Err(e) => return shared.fail(gen, e),
    };
    if !shared.with_gen(gen, |g| g.endpoint = Some(ep.clone())) {
        ep.close().await;
        return;
    }
    let mut addr = EndpointAddr::new(id);
    match invite.relay_hint {
        HINT_CUSTOM => {
            if let Some(u) = &cfg.relay {
                addr = addr.with_relay_url(u.clone());
            }
        }
        h => {
            if let Some(u) = n0_relay(h) {
                addr = addr.with_relay_url(u);
            }
        }
    }
    let alpn = alpn_for(invite.nonce);
    match tokio::time::timeout(CONNECT_TIMEOUT, ep.connect(addr, &alpn)).await {
        Ok(Ok(conn)) => on_connected(shared, gen, conn),
        Ok(Err(e)) => {
            // The host only accepts its room's ALPN: an old / forged nonce ends in TLS alert 120
            // (no_application_protocol). The error text holds no addresses and is never logged.
            let text = format!("{e:?}");
            let code = if text.contains("error 120") || text.contains("NoApplicationProtocol") {
                err::ROOM_GONE
            } else {
                err::CONNECT_FAILED
            };
            shared.fail(gen, code)
        }
        Err(_) => shared.fail(gen, err::TIMEOUT),
    }
}

fn on_connected(shared: Arc<Shared>, gen: u64, conn: Connection) {
    let mut installed = false;
    shared.with_gen(gen, |g| {
        if g.conn.is_none() {
            installed = true;
            g.conn = Some(conn.clone());
            g.state = Some(State::Connected);
            g.connected_at = Some(Instant::now());
            // The path the handshake finished on (usually the relay): "upgraded" means this was
            // the relay and a direct path came later.
            let (kind, _, _) = selected_path(&conn);
            note_path(g, kind);
        }
    });
    if !installed {
        // A stale room, or a second guest that raced the first one through the handshake.
        conn.close(0u32.into(), b"room closed");
        return;
    }
    // Receive loop: datagrams go into a bounded queue that the game thread drains.
    let (s, c) = (shared.clone(), conn.clone());
    tokio::spawn(async move {
        while let Ok(d) = c.read_datagram().await {
            let mut g = s.lock();
            if g.generation != gen {
                break;
            }
            g.received += 1;
            if g.rx.len() >= RX_QUEUE_MAX {
                g.rx.pop_front();
                g.dropped_rx += 1;
            }
            g.rx.push_back(d);
        }
    });
    // Path watcher: records when the selected path first becomes direct, even if nobody polls.
    let (s, c) = (shared.clone(), conn.clone());
    tokio::spawn(async move {
        loop {
            if c.close_reason().is_some() {
                break;
            }
            let (kind, _, _) = selected_path(&c);
            if !s.with_gen(gen, |g| note_path(g, kind)) {
                break;
            }
            tokio::time::sleep(Duration::from_millis(50)).await;
        }
    });
    // Close watcher.
    tokio::spawn(async move {
        let reason = conn.closed().await;
        let code = match reason {
            ConnectionError::ApplicationClosed(_) | ConnectionError::ConnectionClosed(_) => err::PEER_CLOSED,
            ConnectionError::LocallyClosed => err::OK,
            _ => err::CONNECTION_LOST,
        };
        shared.with_gen(gen, |g| {
            g.state = Some(State::Closed);
            g.error = code;
        });
    });
}

/// 0173: dials connection `idx` (reserved by `dial`) once the endpoint is bound.
async fn run_dial(shared: Arc<Shared>, cfg: Config, gen: u64, idx: usize, invite: Invite, id: PublicKey) {
    let fail = |code: i32| {
        shared.with_gen(gen, |g| {
            if let Some(p) = g.peers.get_mut(idx) {
                p.state = Some(State::Failed);
                p.error = code;
            }
        });
    };
    // the room's endpoint (host() binds it on the runtime: it may not be there yet)
    let t0 = Instant::now();
    let ep = loop {
        let (ep, gone) = {
            let g = shared.lock();
            (g.endpoint.clone(), g.generation != gen || matches!(g.state, Some(State::Failed) | Some(State::Closed)))
        };
        if gone {
            return fail(err::BAD_STATE);
        }
        if let Some(ep) = ep {
            break ep;
        }
        if t0.elapsed() > ONLINE_TIMEOUT {
            return fail(err::BIND_FAILED);
        }
        tokio::time::sleep(Duration::from_millis(20)).await;
    };
    let mut addr = EndpointAddr::new(id);
    match invite.relay_hint {
        HINT_CUSTOM => {
            if let Some(u) = &cfg.relay {
                addr = addr.with_relay_url(u.clone());
            }
        }
        h => {
            if let Some(u) = n0_relay(h) {
                addr = addr.with_relay_url(u);
            }
        }
    }
    let alpn = alpn_for(invite.nonce);
    match tokio::time::timeout(CONNECT_TIMEOUT, ep.connect(addr, &alpn)).await {
        Ok(Ok(conn)) => on_peer_connected(shared, gen, Some(idx), conn),
        Ok(Err(e)) => {
            let text = format!("{e:?}");
            fail(if text.contains("error 120") || text.contains("NoApplicationProtocol") { err::ROOM_GONE } else { err::CONNECT_FAILED })
        }
        Err(_) => fail(err::TIMEOUT),
    }
}

/// 0173: a mesh connection made: accepted (`idx` None: a new index) or dialed (its reserved index).
fn on_peer_connected(shared: Arc<Shared>, gen: u64, idx: Option<usize>, conn: Connection) {
    let max = shared.max_peers.load(std::sync::atomic::Ordering::SeqCst);
    let mut slot = None;
    shared.with_gen(gen, |g| {
        let i = match idx {
            Some(i) if i < g.peers.len() && g.peers[i].state == Some(State::Connecting) => i,
            Some(_) => return,
            None => {
                if g.peers.iter().filter(|p| p.active()).count() >= max {
                    return;                     // (two raced through the handshake)
                }
                g.peers.push(Peer::default());
                g.peers.len() - 1
            }
        };
        let p = &mut g.peers[i];
        p.conn = Some(conn.clone());
        p.state = Some(State::Connected);
        p.connected_at = Some(Instant::now());
        let (kind, _, _) = selected_path(&conn);
        note_peer_path(p, kind);
        slot = Some(i);
    });
    let Some(i) = slot else {
        conn.close(0u32.into(), b"room full");
        return;
    };
    let (s, c) = (shared.clone(), conn.clone());
    tokio::spawn(async move {
        while let Ok(d) = c.read_datagram().await {
            let mut g = s.lock();
            if g.generation != gen {
                break;
            }
            let Some(p) = g.peers.get_mut(i) else { break };
            p.received += 1;
            if p.rx.len() >= RX_QUEUE_MAX {
                p.rx.pop_front();
                p.dropped_rx += 1;
            }
            p.rx.push_back(d);
        }
    });
    let (s, c) = (shared.clone(), conn.clone());
    tokio::spawn(async move {
        loop {
            if c.close_reason().is_some() {
                break;
            }
            let (kind, _, _) = selected_path(&c);
            if !s.with_gen(gen, |g| {
                if let Some(p) = g.peers.get_mut(i) {
                    note_peer_path(p, kind)
                }
            }) {
                break;
            }
            tokio::time::sleep(Duration::from_millis(50)).await;
        }
    });
    tokio::spawn(async move {
        let reason = conn.closed().await;
        let code = match reason {
            ConnectionError::ApplicationClosed(_) | ConnectionError::ConnectionClosed(_) => err::PEER_CLOSED,
            ConnectionError::LocallyClosed => err::OK,
            _ => err::CONNECTION_LOST,
        };
        shared.with_gen(gen, |g| {
            if let Some(p) = g.peers.get_mut(i) {
                p.state = Some(State::Closed);
                p.error = code;
            }
        });
    });
}
