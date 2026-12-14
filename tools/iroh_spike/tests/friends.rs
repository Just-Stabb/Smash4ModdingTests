//! 0213: the Friend Code service between three players on a local relay (no internet needed): the mutual check, presence
//! and profile, removal, a restart with the same key, the refused stranger.
use std::time::{Duration, Instant};

use iroh_relay::server::{RelayConfig, RelayUrls, Server, ServerConfig};
use smash4_iroh::{
    err, flags,
    friends::{close, code_for_secret, new_secret, svc, FriendInfo, FriendState, Friends},
};

async fn local_relay() -> (Server, String) {
    let listener = std::net::TcpListener::bind(("127.0.0.1", 0)).unwrap();
    let url = format!("http://127.0.0.1:{}", listener.local_addr().unwrap().port());
    let mut relay = RelayConfig::from_http_listener(listener).unwrap();
    relay.relay_urls = Some(RelayUrls::new([url.parse().unwrap()]).unwrap());
    let mut config = ServerConfig::default();
    config.relay = Some(relay);
    (Server::spawn(config).await.unwrap(), url)
}

fn wait_for(what: &str, secs: u64, mut f: impl FnMut() -> bool) {
    let t = Instant::now();
    while !f() {
        assert!(t.elapsed() < Duration::from_secs(secs), "timed out waiting for {what}");
        std::thread::sleep(Duration::from_millis(25));
    }
}

fn start(relay: &str, secret: &[u8; 32]) -> Friends {
    let f = Friends::new(secret, Some(relay), flags::NO_DISCOVERY).unwrap();
    assert_eq!(f.set_retry(300, 1500, 700), err::OK);
    wait_for("the relay", 20, || f.status().state == svc::ONLINE);
    f
}

fn info(f: &Friends, code: &str) -> Option<FriendInfo> {
    (0..f.friend_count()).map(|i| f.friend_info(i).unwrap()).find(|i| {
        let n = i.code.iter().position(|&b| b == 0).unwrap();
        std::str::from_utf8(&i.code[..n]).unwrap() == code
    })
}

fn state(f: &Friends, code: &str) -> Option<FriendState> {
    info(f, code).map(|i| match i.state {
        0 => FriendState::Offline,
        1 => FriendState::Connecting,
        2 => FriendState::Pending,
        3 => FriendState::Online,
        s => panic!("state {s}"),
    })
}

fn blob(i: &FriendInfo) -> (Vec<u8>, Vec<u8>) {
    (i.presence[..i.presence_len as usize].to_vec(), i.profile[..i.profile_len as usize].to_vec())
}

#[test]
fn mutual_presence_removal_and_restart() {
    let rt = tokio::runtime::Runtime::new().unwrap();
    let (_relay, url) = rt.block_on(local_relay());
    let (ka, kb, kc) = (new_secret(), new_secret(), new_secret());
    let a = start(&url, &ka);
    let b = start(&url, &kb);
    let c = start(&url, &kc);
    let (ca, cb, cc) = (a.my_code(), b.my_code(), c.my_code());
    assert_eq!(ca, code_for_secret(&ka, true), "the code is the key's, known before any network");
    assert_eq!(ca.len(), 71);
    assert!(ca != cb && cb != cc && ca != cc);

    // codes that aren't friends' codes, and one's own
    assert_eq!(a.add(&ca), err::OWN_CODE);
    assert_eq!(a.add("12345"), err::CODE_LENGTH);
    assert_eq!(a.friend_count(), 0);

    a.set_profile(b"A's profile");
    a.set_presence(b"A online");
    b.set_profile(b"B's profile");
    b.set_presence(b"B online");

    // one side only: A adds B; B hasn't added A: A sees B pending, B refused one connection, B's list stays empty
    assert_eq!(a.add(&cb), err::OK);
    assert_eq!(a.add(&cb.to_lowercase().replace('-', "")), err::OK, "the same code spelled another way isn't a second friend");
    assert_eq!(a.friend_count(), 1);
    wait_for("A sees B pending", 20, || state(&a, &cb) == Some(FriendState::Pending));
    assert_eq!(info(&a, &cb).unwrap().reason, close::NOT_ADDED as i32);
    assert!(b.status().refused >= 1);
    assert_eq!(b.status().incoming, 1, "0216: one player added B's code (however often A asked)");
    assert_eq!(b.friend_count(), 0);
    assert_eq!(info(&a, &cb).unwrap().profile_len, 0, "nothing of B's reaches A before B adds A");

    // B adds A: both online, each with the other's profile and presence; A leaves B's incoming count
    assert_eq!(b.add(&ca), err::OK);
    assert_eq!(b.status().incoming, 0);
    wait_for("both online", 20, || state(&a, &cb) == Some(FriendState::Online) && state(&b, &ca) == Some(FriendState::Online));
    wait_for("the blobs", 10, || {
        blob(&info(&a, &cb).unwrap()) == (b"B online".to_vec(), b"B's profile".to_vec())
            && blob(&info(&b, &ca).unwrap()) == (b"A online".to_vec(), b"A's profile".to_vec())
    });
    assert_eq!(a.status().online, 1);
    assert!(info(&a, &cb).unwrap().rtt_ms >= 0);

    // a presence change reaches the friend at once (not at the heartbeat)
    b.set_presence(b"B in a room");
    let t = Instant::now();
    wait_for("the new presence", 5, || blob(&info(&a, &cb).unwrap()).0 == b"B in a room");
    assert!(t.elapsed() < Duration::from_secs(3));

    // a stranger with A's code (C) is refused: C sees A pending, A's list doesn't change, nothing of A's reaches C
    let refused_before = a.status().refused;
    assert_eq!(c.add(&ca), err::OK);
    wait_for("C sees A pending", 20, || state(&c, &ca) == Some(FriendState::Pending));
    assert!(a.status().refused > refused_before);
    assert_eq!(a.status().incoming, 1, "0216: C counted once, B (a friend now) not");
    assert_eq!(a.friend_count(), 1);
    assert_eq!(info(&c, &ca).unwrap().profile_len, 0);
    assert_eq!(info(&c, &ca).unwrap().presence_len, 0);

    // one connection per pair, however often both dialed
    std::thread::sleep(Duration::from_millis(1500));
    assert_eq!(state(&a, &cb), Some(FriendState::Online));
    assert_eq!(state(&b, &ca), Some(FriendState::Online));

    // A restarts with the same key: the same code, and B finds A again by itself
    a.close();
    wait_for("B sees A offline", 20, || state(&b, &ca) == Some(FriendState::Offline));
    let a = start(&url, &ka);
    assert_eq!(a.my_code(), ca);
    assert_eq!(a.add(&cb), err::OK);
    a.set_presence(b"A back");
    wait_for("online again", 30, || state(&a, &cb) == Some(FriendState::Online) && state(&b, &ca) == Some(FriendState::Online));
    wait_for("A's new presence", 10, || blob(&info(&b, &ca).unwrap()).0 == b"A back");

    // B removes A: A sees B pending (removed); B's list is empty; A asking again is refused
    assert_eq!(b.remove(&ca), err::OK);
    assert_eq!(b.friend_count(), 0);
    wait_for("A sees B pending again", 20, || state(&a, &cb) == Some(FriendState::Pending));
    let r = info(&a, &cb).unwrap().reason;
    assert!(r == close::REMOVED as i32 || r == close::NOT_ADDED as i32, "reason {r}");
    assert_eq!(b.remove(&ca), err::INVALID_ARG);

    a.close();
    b.close();
    c.close();
}

#[test]
fn bad_codes_without_network() {
    use smash4_iroh::friends::check_friend_code;
    let k = new_secret();
    let code = code_for_secret(&k, false);
    assert_eq!(check_friend_code(&code), err::OK);
    let mut typo: Vec<char> = code.chars().collect();
    typo[3] = if typo[3] == 'A' { 'B' } else { 'A' };
    let typo: String = typo.into_iter().collect();
    assert!(check_friend_code(&typo) < 0);
    // a room invite code isn't a Friend Code
    let room = smash4_iroh::code::encode(&smash4_iroh::Invite { relay_hint: 1, nonce: 5, endpoint_id: [7u8; 32] });
    assert_eq!(check_friend_code(&room), err::NOT_FRIEND_CODE);
}
