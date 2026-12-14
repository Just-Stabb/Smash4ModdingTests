//! Invite codes.
//!
//! A code carries the host's iroh endpoint id (its 32-byte public key), a per-room nonce and a relay
//! hint. No IP address or port is in it. Layout (300 bits, 60 base32 characters):
//!
//! | bits | field                                                                  |
//! |------|------------------------------------------------------------------------|
//! | 2    | version (1)                                                            |
//! | 3    | relay hint (0 = none, 1..4 = n0's public relays, 5 = custom relay)     |
//! | 20   | room nonce                                                             |
//! | 256  | endpoint id                                                            |
//! | 19   | checksum (CRC-32 of the fields above, top 19 bits)                     |
//!
//! The first 25 bits (version, hint, nonce) are XORed with a mask derived from the endpoint id, so the
//! code has no fixed-looking characters. Characters are Crockford base32 (`0-9 A-Z` without
//! `I L O U`), printed in 12 groups of 5 joined by dashes (71 characters with the dashes). Decoding
//! ignores dashes, spaces and case and reads `I`/`L` as `1` and `O` as `0`.
//!
//! Friend Codes (patch 0213, docs/friend-codes.md) use the same layout with version 2: a player's permanent code, the
//! endpoint id of their persistent friends key, the 20 nonce bits reserved (0). A room invite code (version 1) and a
//! Friend Code (version 2) can't be taken for each other.

pub const CODE_VERSION: u8 = 1;
/// 0213: a Friend Code's version (the same 60 characters; the nonce bits are 0).
pub const FRIEND_VERSION: u8 = 2;
pub const CODE_CHARS: usize = 60;
pub const GROUP: usize = 5;
/// Printed length with the dashes.
pub const CODE_PRINTED_LEN: usize = CODE_CHARS + CODE_CHARS / GROUP - 1;
pub const NONCE_BITS: u32 = 20;
pub const NONCE_MASK: u32 = (1 << NONCE_BITS) - 1;
const CHECK_BITS: u32 = 19;
const TOTAL_BITS: usize = 2 + 3 + 20 + 256 + 19;

const ALPHABET: &[u8; 32] = b"0123456789ABCDEFGHJKMNPQRSTVWXYZ";

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Invite {
    pub relay_hint: u8,
    pub nonce: u32,
    pub endpoint_id: [u8; 32],
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum CodeError {
    /// Not 60 characters once dashes and spaces are removed.
    Length,
    /// A character outside the alphabet.
    Character,
    /// The checksum doesn't match (a typo, or a mangled copy).
    Checksum,
    /// Made by a newer / different version of the program.
    Version,
    /// 0213: a room invite code given where a Friend Code is wanted (or the other way round is `Version`).
    NotFriendCode,
}

fn crc32(data: &[u8], init: u32) -> u32 {
    let mut crc = !init;
    for &b in data {
        crc ^= b as u32;
        for _ in 0..8 {
            crc = if crc & 1 != 0 { (crc >> 1) ^ 0xEDB8_8320 } else { crc >> 1 };
        }
    }
    !crc
}

fn checksum(version: u8, hint: u8, nonce: u32, id: &[u8; 32]) -> u32 {
    let mut buf = Vec::with_capacity(36);
    buf.push((version << 3) | hint);
    buf.extend_from_slice(&nonce.to_be_bytes()[1..]);
    buf.extend_from_slice(id);
    crc32(&buf, 0) >> (32 - CHECK_BITS)
}

/// 25-bit mask for the version / hint / nonce bits, from the endpoint id.
fn whitening(id: &[u8; 32]) -> u32 {
    crc32(id, 0x5334_4E50) & ((1 << 25) - 1)
}

struct BitWriter {
    bits: Vec<bool>,
}
impl BitWriter {
    fn put(&mut self, value: u64, n: u32) {
        for i in (0..n).rev() {
            self.bits.push((value >> i) & 1 != 0);
        }
    }
}

struct BitReader<'a> {
    bits: &'a [bool],
    pos: usize,
}
impl BitReader<'_> {
    fn get(&mut self, n: u32) -> u64 {
        let mut v = 0u64;
        for _ in 0..n {
            v = (v << 1) | self.bits[self.pos] as u64;
            self.pos += 1;
        }
        v
    }
}

/// Encodes an invite as the printed code (with dashes).
pub fn encode(inv: &Invite) -> String {
    encode_version(CODE_VERSION, inv)
}

/// 0213: encodes a Friend Code (version 2) for an endpoint id and relay hint.
pub fn encode_friend(relay_hint: u8, endpoint_id: &[u8; 32]) -> String {
    encode_version(FRIEND_VERSION, &Invite { relay_hint, nonce: 0, endpoint_id: *endpoint_id })
}

fn encode_version(version: u8, inv: &Invite) -> String {
    assert!(version < 4 && inv.relay_hint < 8 && inv.nonce <= NONCE_MASK);
    let head = ((version as u32) << 23) | ((inv.relay_hint as u32) << 20) | inv.nonce;
    let head = head ^ whitening(&inv.endpoint_id);
    let mut w = BitWriter { bits: Vec::with_capacity(TOTAL_BITS) };
    w.put(head as u64, 25);
    for &b in &inv.endpoint_id {
        w.put(b as u64, 8);
    }
    w.put(checksum(version, inv.relay_hint, inv.nonce, &inv.endpoint_id) as u64, CHECK_BITS);
    debug_assert_eq!(w.bits.len(), TOTAL_BITS);
    let mut out = String::with_capacity(CODE_PRINTED_LEN);
    for (i, chunk) in w.bits.chunks(5).enumerate() {
        if i > 0 && i % GROUP == 0 {
            out.push('-');
        }
        let v = chunk.iter().fold(0usize, |a, &b| (a << 1) | b as usize);
        out.push(ALPHABET[v] as char);
    }
    out
}

fn char_value(c: char) -> Option<u8> {
    let c = match c.to_ascii_uppercase() {
        'O' => '0',
        'I' | 'L' => '1',
        c => c,
    };
    ALPHABET.iter().position(|&a| a as char == c).map(|p| p as u8)
}

/// Decodes a code as typed or pasted.
pub fn decode(text: &str) -> Result<Invite, CodeError> {
    let (version, inv) = decode_any(text)?;
    if version != CODE_VERSION {
        return Err(CodeError::Version);
    }
    Ok(inv)
}

/// 0213: decodes a Friend Code: (relay hint, endpoint id). A room invite code gives `NotFriendCode`.
pub fn decode_friend(text: &str) -> Result<(u8, [u8; 32]), CodeError> {
    let (version, inv) = decode_any(text)?;
    if version == CODE_VERSION {
        return Err(CodeError::NotFriendCode);
    }
    if version != FRIEND_VERSION || inv.nonce != 0 {
        return Err(CodeError::Version);
    }
    Ok((inv.relay_hint, inv.endpoint_id))
}

/// The checksum checked, the version given back (not checked).
fn decode_any(text: &str) -> Result<(u8, Invite), CodeError> {
    let chars: Vec<char> = text
        .chars()
        .filter(|c| !matches!(c, '-' | ' ' | '\t' | '\r' | '\n' | '_' | '.'))
        .collect();
    if chars.len() != CODE_CHARS {
        return Err(CodeError::Length);
    }
    let mut bits = Vec::with_capacity(CODE_CHARS * 5);
    for c in chars {
        let v = char_value(c).ok_or(CodeError::Character)?;
        for i in (0..5).rev() {
            bits.push((v >> i) & 1 != 0);
        }
    }
    let mut r = BitReader { bits: &bits, pos: 0 };
    let head_w = r.get(25) as u32;
    let mut id = [0u8; 32];
    for b in id.iter_mut() {
        *b = r.get(8) as u8;
    }
    let check = r.get(CHECK_BITS) as u32;
    let head = head_w ^ whitening(&id);
    let version = (head >> 23) as u8;
    let hint = ((head >> 20) & 7) as u8;
    let nonce = head & NONCE_MASK;
    if checksum(version, hint, nonce, &id) != check {
        return Err(CodeError::Checksum);
    }
    Ok((version, Invite { relay_hint: hint, nonce, endpoint_id: id }))
}

#[cfg(test)]
mod tests {
    use super::*;

    fn sample(seed: u8) -> Invite {
        let mut id = [0u8; 32];
        for (i, b) in id.iter_mut().enumerate() {
            *b = (i as u8).wrapping_mul(37).wrapping_add(seed).rotate_left(3);
        }
        Invite { relay_hint: seed % 6, nonce: (seed as u32 * 40503) & NONCE_MASK, endpoint_id: id }
    }

    #[test]
    fn crc32_known_value() {
        assert_eq!(crc32(b"123456789", 0), 0xCBF4_3926);
    }

    #[test]
    fn roundtrip_and_length() {
        for seed in 0..=255u8 {
            let inv = sample(seed);
            let code = encode(&inv);
            assert_eq!(code.len(), CODE_PRINTED_LEN);
            assert_eq!(CODE_PRINTED_LEN, 71);
            assert_eq!(code.chars().filter(|&c| c != '-').count(), 60);
            assert_eq!(decode(&code), Ok(inv));
        }
    }

    #[test]
    fn random_roundtrip() {
        for _ in 0..2000 {
            let inv = Invite {
                relay_hint: rand::random::<u8>() % 8,
                nonce: rand::random::<u32>() & NONCE_MASK,
                endpoint_id: rand::random(),
            };
            assert_eq!(decode(&encode(&inv)), Ok(inv));
        }
    }

    #[test]
    fn lenient_input() {
        let inv = sample(7);
        let code = encode(&inv);
        assert_eq!(decode(&code.to_lowercase()), Ok(inv));
        assert_eq!(decode(&code.replace('-', "")), Ok(inv));
        assert_eq!(decode(&format!("  {}\r\n", code.replace('-', " "))), Ok(inv));
        // O / I / L typed for 0 / 1.
        let swapped: String = code.chars().map(|c| match c { '0' => 'O', '1' => 'l', c => c }).collect();
        assert_eq!(decode(&swapped), Ok(inv));
    }

    #[test]
    fn single_typos_are_caught() {
        let inv = sample(42);
        let code: Vec<char> = encode(&inv).chars().filter(|&c| c != '-').collect();
        let mut caught = 0;
        let mut total = 0;
        for pos in 0..code.len() {
            for &a in ALPHABET.iter() {
                let a = a as char;
                if a == code[pos] {
                    continue;
                }
                let mut t = code.clone();
                t[pos] = a;
                let s: String = t.into_iter().collect();
                total += 1;
                match decode(&s) {
                    Err(CodeError::Checksum) | Err(CodeError::Version) => caught += 1,
                    other => panic!("typo at {pos} not caught: {other:?}"),
                }
            }
        }
        assert_eq!(caught, total);
    }

    #[test]
    fn swapped_neighbours_are_caught() {
        let inv = sample(99);
        let code: Vec<char> = encode(&inv).chars().filter(|&c| c != '-').collect();
        for pos in 0..code.len() - 1 {
            if code[pos] == code[pos + 1] {
                continue;
            }
            let mut t = code.clone();
            t.swap(pos, pos + 1);
            let s: String = t.into_iter().collect();
            assert!(decode(&s).is_err(), "swap at {pos} not caught");
        }
    }

    #[test]
    fn bad_lengths_and_chars() {
        let code = encode(&sample(1));
        assert_eq!(decode(&code[..code.len() - 1]), Err(CodeError::Length));
        assert_eq!(decode(&format!("{code}A")), Err(CodeError::Length));
        assert_eq!(decode(""), Err(CodeError::Length));
        let bad = format!("U{}", &code[1..]);
        assert_eq!(decode(&bad), Err(CodeError::Character));
    }

    #[test]
    fn nonce_changes_the_code() {
        let a = sample(3);
        let mut b = a;
        b.nonce ^= 1;
        let (ca, cb) = (encode(&a), encode(&b));
        assert_ne!(ca, cb);
        // Whitening: the nonce change shows up in the first group, and the id part is unchanged.
        assert_ne!(&ca[..5], &cb[..5]);
    }

    #[test]
    fn friend_codes_roundtrip_and_stay_apart() {
        for seed in 0..=63u8 {
            let inv = sample(seed);
            let fc = encode_friend(inv.relay_hint, &inv.endpoint_id);
            assert_eq!(fc.len(), CODE_PRINTED_LEN);
            assert_eq!(decode_friend(&fc), Ok((inv.relay_hint, inv.endpoint_id)));
            assert_eq!(decode_friend(&fc.to_lowercase().replace('-', " ")), Ok((inv.relay_hint, inv.endpoint_id)));
            // a Friend Code is never a room code, and a room code is never a Friend Code
            assert_eq!(decode(&fc), Err(CodeError::Version));
            assert_eq!(decode_friend(&encode(&inv)), Err(CodeError::NotFriendCode));
            assert_ne!(fc, encode(&Invite { nonce: 0, ..inv }));
        }
    }

    #[test]
    fn friend_code_typos_are_caught() {
        let inv = sample(17);
        let code: Vec<char> = encode_friend(0, &inv.endpoint_id).chars().filter(|&c| c != '-').collect();
        for pos in 0..code.len() {
            for &a in ALPHABET.iter() {
                if a as char == code[pos] {
                    continue;
                }
                let mut t = code.clone();
                t[pos] = a as char;
                let s: String = t.into_iter().collect();
                assert!(decode_friend(&s).is_err(), "typo at {pos} not caught");
            }
        }
    }

    #[test]
    fn no_constant_prefix() {
        // Version and hint are whitened: different ids give different first characters.
        let firsts: std::collections::HashSet<char> =
            (0..64u8).map(|s| encode(&sample(s)).chars().next().unwrap()).collect();
        assert!(firsts.len() > 10, "first character too predictable: {firsts:?}");
    }
}
