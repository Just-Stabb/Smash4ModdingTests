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

fn n0_relay(hint: u8) -> Option<RelayUrl> {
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
}

struct Shared {
    inner: Mutex<Inner>,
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
            shared: Arc::new(Shared { inner: Mutex::new(Inner::default()) }),
        })
    }

    fn rt(&self) -> &tokio::runtime::Runtime {
        self.rt.as_ref().expect("runtime")
    }

    /// Ends the current room / connection (if any) without blocking and starts a new generation.
    fn reset(&self) -> u64 {
        let (old_ep, old_conn, gen) = {
            let mut g = self.shared.lock();
            let gen = g.generation + 1;
            let old_ep = g.endpoint.take();
            let old_conn = g.conn.take();
            *g = Inner { generation: gen, ..Inner::default() };
            (old_ep, old_conn, gen)
        };
        if let Some(c) = old_conn {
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
        self.rt().spawn(run_host(shared, cfg, gen, nonce));
        err::OK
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
        let (ep, conn) = {
            let mut g = self.shared.lock();
            g.generation += 1;
            g.state = Some(State::Closed);
            (g.endpoint.take(), g.conn.take())
        };
        if let Some(c) = conn {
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

fn code_error(e: CodeError) -> i32 {
    match e {
        CodeError::Length => err::CODE_LENGTH,
        CodeError::Character => err::CODE_CHAR,
        CodeError::Checksum => err::CODE_CHECKSUM,
        CodeError::Version => err::CODE_VERSION,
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

async fn bind(cfg: &Config, host_alpn: Option<Vec<u8>>) -> Result<Endpoint, i32> {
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
        } else {
            b = b.address_lookup(PkarrResolver::n0_dns()).address_lookup(DnsAddressLookup::n0_dns());
        }
    }
    if let Some(a) = host_alpn {
        b = b.alpns(vec![a]);
    }
    b.bind().await.map_err(|_| err::BIND_FAILED)
}

async fn run_host(shared: Arc<Shared>, cfg: Config, gen: u64, nonce: u32) {
    let alpn = alpn_for(nonce);
    let ep = match bind(&cfg, Some(alpn.clone())).await {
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
    // Accept one guest; refuse everyone else for the rest of the room.
    while let Some(incoming) = ep.accept().await {
        let busy = {
            let g = shared.lock();
            g.generation != gen || g.conn.is_some()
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
            on_connected(shared2, gen, conn);
        });
    }
}

async fn run_guest(shared: Arc<Shared>, cfg: Config, gen: u64, invite: Invite, id: PublicKey) {
    let ep = match bind(&cfg, None).await {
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
