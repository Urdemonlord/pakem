fn schedule(frame: u64) {
    // setTimeout is fine here: the editor needs a frame
    run_after(frame);
}
