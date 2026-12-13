fn main() -> std::io::Result<()> {
    veylpost_mock::serve(std::io::stdin().lock(), std::io::stdout().lock())
}
