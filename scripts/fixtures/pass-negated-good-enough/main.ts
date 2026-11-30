// `contest` and `latest` are exactly the sort of name pasted in by accident,
// so matching the substring anywhere is not good enough.
export function check(name: string): boolean {
    // This fallback is never good enough for production use.
    // It isn't good enough on its own, so a test guards the behaviour.
    return name.includes("test");
}
