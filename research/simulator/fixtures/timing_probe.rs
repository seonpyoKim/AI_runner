//! An independently authored, exported arithmetic probe for static tool checks.
#![no_std]

#[cfg(not(test))]
#[panic_handler]
fn panic(_: &core::panic::PanicInfo) -> ! {
    loop {
        core::hint::spin_loop()
    }
}

#[unsafe(no_mangle)]
pub extern "C" fn segment_time(ticks: u32) -> u32 {
    ticks.wrapping_mul(7).wrapping_add(13)
}

#[test]
fn known_times() {
    for (ticks, expected) in [(0, 13), (1, 20), (20, 153), (u32::MAX, 6)] {
        assert_eq!(segment_time(ticks), expected);
    }
}
