//! The C API (see include/smash4_iroh.h). Every function is safe to call with a NULL handle and
//! never unwinds across the boundary (the release profile aborts on panic; in debug builds a panic
//! is caught and turned into an error code).

use std::{
    ffi::{c_char, c_int, c_void, CStr},
    panic::{catch_unwind, AssertUnwindSafe},
};

use crate::{err, Net, Status};

/// Opaque handle.
pub struct S4iNet(Net);

fn guard<T>(fallback: T, f: impl FnOnce() -> T) -> T {
    catch_unwind(AssertUnwindSafe(f)).unwrap_or(fallback)
}

unsafe fn opt_str<'a>(p: *const c_char) -> Option<&'a str> {
    if p.is_null() {
        None
    } else {
        CStr::from_ptr(p).to_str().ok()
    }
}

/// Copies `s` (NUL-terminated) into `buf`. Returns OK or BUFFER_SMALL.
unsafe fn write_str(s: &str, buf: *mut c_char, cap: c_int) -> c_int {
    if buf.is_null() || cap <= 0 {
        return err::INVALID_ARG;
    }
    if s.len() + 1 > cap as usize {
        return err::BUFFER_SMALL;
    }
    std::ptr::copy_nonoverlapping(s.as_ptr(), buf as *mut u8, s.len());
    *buf.add(s.len()) = 0;
    err::OK
}

#[no_mangle]
pub unsafe extern "C" fn s4i_create(relay_url: *const c_char, flags: u32) -> *mut S4iNet {
    guard(std::ptr::null_mut(), || {
        let relay = if relay_url.is_null() {
            None
        } else {
            match opt_str(relay_url) {
                Some(s) => Some(s),
                None => return std::ptr::null_mut(),
            }
        };
        match Net::new(relay, flags) {
            Ok(n) => Box::into_raw(Box::new(S4iNet(n))),
            Err(_) => std::ptr::null_mut(),
        }
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4i_host(net: *mut S4iNet) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n.0.host())
}

#[no_mangle]
pub unsafe extern "C" fn s4i_get_code(net: *mut S4iNet, buf: *mut c_char, cap: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    guard(err::RUNTIME, || match n.0.code() {
        Ok(c) => write_str(&c, buf, cap),
        Err(e) => e,
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4i_join(net: *mut S4iNet, code: *const c_char) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    let Some(code) = opt_str(code) else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n.0.join(code))
}

#[no_mangle]
pub unsafe extern "C" fn s4i_check_code(code: *const c_char) -> c_int {
    let Some(code) = opt_str(code) else { return err::INVALID_ARG };
    guard(err::RUNTIME, || crate::check_code(code))
}

#[no_mangle]
pub unsafe extern "C" fn s4i_send(net: *mut S4iNet, data: *const c_void, len: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if len < 0 || (data.is_null() && len > 0) {
        return err::INVALID_ARG;
    }
    let slice = if len == 0 { &[][..] } else { std::slice::from_raw_parts(data as *const u8, len as usize) };
    guard(err::RUNTIME, || n.0.send(slice))
}

#[no_mangle]
pub unsafe extern "C" fn s4i_recv(net: *mut S4iNet, buf: *mut c_void, cap: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if buf.is_null() || cap <= 0 {
        return err::INVALID_ARG;
    }
    let slice = std::slice::from_raw_parts_mut(buf as *mut u8, cap as usize);
    guard(err::RUNTIME, || match n.0.recv(slice) {
        Ok(len) => len as c_int,
        Err(e) => e,
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4i_status(net: *mut S4iNet, out: *mut Status) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if out.is_null() {
        return err::INVALID_ARG;
    }
    guard(err::RUNTIME, || {
        *out = n.0.status();
        err::OK
    })
}

// ---- 0173: mesh mode (several connections on one endpoint; docs/rollback-4p.md) ----

#[no_mangle]
pub unsafe extern "C" fn s4i_set_max_peers(net: *mut S4iNet, n: c_int) -> c_int {
    let Some(n0) = net.as_ref() else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n0.0.set_max_peers(n))
}

#[no_mangle]
pub unsafe extern "C" fn s4i_dial(net: *mut S4iNet, code: *const c_char) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    let Some(code) = opt_str(code) else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n.0.dial(code))
}

#[no_mangle]
pub unsafe extern "C" fn s4i_peer_count(net: *mut S4iNet) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n.0.peer_count())
}

#[no_mangle]
pub unsafe extern "C" fn s4i_peer_status(net: *mut S4iNet, peer: c_int, out: *mut Status) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if out.is_null() {
        return err::INVALID_ARG;
    }
    guard(err::RUNTIME, || match n.0.peer_status(peer) {
        Ok(s) => {
            *out = s;
            err::OK
        }
        Err(e) => e,
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4i_send_to(net: *mut S4iNet, peer: c_int, data: *const c_void, len: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if len < 0 || (data.is_null() && len > 0) {
        return err::INVALID_ARG;
    }
    let slice = if len == 0 { &[][..] } else { std::slice::from_raw_parts(data as *const u8, len as usize) };
    guard(err::RUNTIME, || n.0.send_to(peer, slice))
}

#[no_mangle]
pub unsafe extern "C" fn s4i_recv_from(net: *mut S4iNet, peer: c_int, buf: *mut c_void, cap: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if buf.is_null() || cap <= 0 {
        return err::INVALID_ARG;
    }
    let slice = std::slice::from_raw_parts_mut(buf as *mut u8, cap as usize);
    guard(err::RUNTIME, || match n.0.recv_from(peer, slice) {
        Ok(len) => len as c_int,
        Err(e) => e,
    })
}

// ---- 0213: the Friend Code service (friends.rs; docs/friend-codes.md) ----

/// Opaque handle of the friends service.
pub struct S4fNet(crate::friends::Friends);

#[no_mangle]
pub unsafe extern "C" fn s4f_new_secret(out: *mut u8) -> c_int {
    if out.is_null() {
        return err::INVALID_ARG;
    }
    guard(err::RUNTIME, || {
        let s = crate::friends::new_secret();
        std::ptr::copy_nonoverlapping(s.as_ptr(), out, 32);
        err::OK
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4f_code_for_secret(secret: *const u8, custom_relay: c_int, buf: *mut c_char, cap: c_int) -> c_int {
    if secret.is_null() {
        return err::INVALID_ARG;
    }
    let mut k = [0u8; 32];
    std::ptr::copy_nonoverlapping(secret, k.as_mut_ptr(), 32);
    guard(err::RUNTIME, || write_str(&crate::friends::code_for_secret(&k, custom_relay != 0), buf, cap))
}

#[no_mangle]
pub unsafe extern "C" fn s4f_check_code(code: *const c_char) -> c_int {
    let Some(code) = opt_str(code) else { return err::INVALID_ARG };
    guard(err::RUNTIME, || crate::friends::check_friend_code(code))
}

/// The code in its printed form (12 groups of 5, upper case), so two spellings of one code compare equal.
#[no_mangle]
pub unsafe extern "C" fn s4f_normalize_code(code: *const c_char, buf: *mut c_char, cap: c_int) -> c_int {
    let Some(code) = opt_str(code) else { return err::INVALID_ARG };
    guard(err::RUNTIME, || match crate::code::decode_friend(code) {
        Ok((hint, id)) => write_str(&crate::code::encode_friend(hint, &id), buf, cap),
        Err(e) => crate::code_error(e),
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4f_create(secret: *const u8, relay_url: *const c_char, flags: u32) -> *mut S4fNet {
    if secret.is_null() {
        return std::ptr::null_mut();
    }
    let mut k = [0u8; 32];
    std::ptr::copy_nonoverlapping(secret, k.as_mut_ptr(), 32);
    guard(std::ptr::null_mut(), || {
        let relay = if relay_url.is_null() {
            None
        } else {
            match opt_str(relay_url) {
                Some(s) => Some(s),
                None => return std::ptr::null_mut(),
            }
        };
        match crate::friends::Friends::new(&k, relay, flags) {
            Ok(f) => Box::into_raw(Box::new(S4fNet(f))),
            Err(_) => std::ptr::null_mut(),
        }
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4f_my_code(net: *mut S4fNet, buf: *mut c_char, cap: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    guard(err::RUNTIME, || write_str(&n.0.my_code(), buf, cap))
}

#[no_mangle]
pub unsafe extern "C" fn s4f_add(net: *mut S4fNet, code: *const c_char) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    let Some(code) = opt_str(code) else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n.0.add(code))
}

#[no_mangle]
pub unsafe extern "C" fn s4f_remove(net: *mut S4fNet, code: *const c_char) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    let Some(code) = opt_str(code) else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n.0.remove(code))
}

#[no_mangle]
pub unsafe extern "C" fn s4f_set_profile(net: *mut S4fNet, data: *const c_void, len: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if len < 0 || (data.is_null() && len > 0) {
        return err::INVALID_ARG;
    }
    let slice = if len == 0 { &[][..] } else { std::slice::from_raw_parts(data as *const u8, len as usize) };
    guard(err::RUNTIME, || n.0.set_profile(slice))
}

#[no_mangle]
pub unsafe extern "C" fn s4f_set_presence(net: *mut S4fNet, data: *const c_void, len: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if len < 0 || (data.is_null() && len > 0) {
        return err::INVALID_ARG;
    }
    let slice = if len == 0 { &[][..] } else { std::slice::from_raw_parts(data as *const u8, len as usize) };
    guard(err::RUNTIME, || n.0.set_presence(slice))
}

#[no_mangle]
pub unsafe extern "C" fn s4f_set_retry(net: *mut S4fNet, min_ms: u32, max_ms: u32, pending_ms: u32) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n.0.set_retry(min_ms, max_ms, pending_ms))
}

#[no_mangle]
pub unsafe extern "C" fn s4f_status(net: *mut S4fNet, out: *mut crate::friends::ServiceStatus) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if out.is_null() {
        return err::INVALID_ARG;
    }
    guard(err::RUNTIME, || {
        *out = n.0.status();
        err::OK
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4f_friend_count(net: *mut S4fNet) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    guard(err::RUNTIME, || n.0.friend_count())
}

#[no_mangle]
pub unsafe extern "C" fn s4f_friend(net: *mut S4fNet, i: c_int, out: *mut crate::friends::FriendInfo) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if out.is_null() {
        return err::INVALID_ARG;
    }
    guard(err::RUNTIME, || match n.0.friend_info(i) {
        Ok(f) => {
            *out = f;
            err::OK
        }
        Err(e) => e,
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4f_set_picture(net: *mut S4fNet, data: *const c_void, len: c_int) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if len < 0 || (data.is_null() && len > 0) {
        return err::INVALID_ARG;
    }
    let slice = if len == 0 { &[][..] } else { std::slice::from_raw_parts(data as *const u8, len as usize) };
    guard(err::RUNTIME, || n.0.set_picture(slice))
}

#[no_mangle]
pub unsafe extern "C" fn s4f_friend_picture(net: *mut S4fNet, i: c_int, buf: *mut c_void, cap: c_int, updates: *mut u32) -> c_int {
    let Some(n) = net.as_ref() else { return err::INVALID_ARG };
    if cap < 0 || (buf.is_null() && cap > 0) {
        return err::INVALID_ARG;
    }
    let out: &mut [u8] = if cap == 0 { &mut [] } else { std::slice::from_raw_parts_mut(buf as *mut u8, cap as usize) };
    guard(err::RUNTIME, || match n.0.friend_picture(i, out) {
        Ok((len, u)) => {
            if !updates.is_null() {
                *updates = u;
            }
            len.min(i32::MAX as usize) as c_int
        }
        Err(e) => e,
    })
}

#[no_mangle]
pub unsafe extern "C" fn s4f_close(net: *mut S4fNet) {
    if net.is_null() {
        return;
    }
    let b = Box::from_raw(net);
    let _ = catch_unwind(AssertUnwindSafe(move || b.0.close()));
}

#[no_mangle]
pub unsafe extern "C" fn s4i_close(net: *mut S4iNet) {
    if net.is_null() {
        return;
    }
    let b = Box::from_raw(net);
    let _ = catch_unwind(AssertUnwindSafe(move || b.0.close()));
}

/// Static, NUL-terminated text for a result code (never NULL).
#[no_mangle]
pub extern "C" fn s4i_error_text(code: c_int) -> *const c_char {
    use std::{ffi::CString, sync::OnceLock};
    static TEXTS: OnceLock<Vec<(i32, CString)>> = OnceLock::new();
    let t = TEXTS.get_or_init(|| (-20..=1).map(|c| (c, CString::new(err::text(c)).unwrap())).collect());
    t.iter().find(|(k, _)| *k == code).map(|(_, s)| s.as_ptr()).unwrap_or(c"unknown error".as_ptr())
}

#[no_mangle]
pub extern "C" fn s4i_version() -> *const c_char {
    c"smash4_iroh 0.1.0 (iroh 1.6.0; mesh)".as_ptr()
}
