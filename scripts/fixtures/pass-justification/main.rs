fn retry() {
    // Retry with backoff: the upstream API drops idle connections after 30s.
    backoff();
}
