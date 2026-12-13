//! Shared spike workload. Only the trusted sibling process speaks this protocol.
use std::{
    io::{self, BufRead, BufReader, Write},
    process::{Child, ChildStdout, Command, Stdio},
};

pub const TOTAL: usize = 1000;
pub const PAGE: usize = 10;
pub const FONT: &str = "DejaVu Sans";
pub const DRAFT: &str = "Hi Zoë,\nI’ll check it today. Danke!";
pub const SIZE_QUICK: (u32, u32) = (560, 360);
pub const SIZE_INBOX: (u32, u32) = (840, 600);
const FIXTURE: &str = include_str!("../../../tests/fixtures/review.eml");

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct MessageKey {
    pub account: usize,
    pub id: usize,
}

fn key(row: usize, accounts: usize) -> MessageKey {
    MessageKey {
        account: row % accounts + 1,
        id: row / accounts + 1,
    }
}

fn response(request: &str) -> Option<Vec<String>> {
    let mut fields = request.split_ascii_whitespace();
    if fields.next()? != "v1" {
        return None;
    }
    let op = fields.next()?;
    let accounts: usize = fields.next()?.parse().ok()?;
    let start: usize = fields.next()?.parse().ok()?;
    if !(1..=20).contains(&accounts) || start >= TOTAL || fields.next().is_some() {
        return None;
    }
    let sender = FIXTURE
        .lines()
        .next()?
        .strip_prefix("From: ")?
        .split(" <")
        .next()?;
    let subject = FIXTURE.lines().nth(2)?.strip_prefix("Subject: ")?;
    let body = FIXTURE.split_once("\n\n")?.1.trim();
    let k = key(start, accounts);
    match op {
        "preview" => Some(vec![
            format!("Studio {:02}    /    {sender}", k.account),
            subject.into(),
            body.into(),
        ]),
        "list" if start <= TOTAL - PAGE => Some(
            (start..start + PAGE)
                .map(|n| {
                    let k = key(n, accounts);
                    format!(
                        "●    Studio {:02}      {sender}        {subject}     ·     #{:04}",
                        k.account, k.id
                    )
                })
                .collect(),
        ),
        _ => None,
    }
}

pub fn serve(input: impl BufRead, mut output: impl Write) -> io::Result<()> {
    for request in input.lines() {
        let lines = response(&request?).ok_or(io::ErrorKind::InvalidData)?;
        for line in lines {
            writeln!(output, "{line}")?;
        }
        output.flush()?;
    }
    Ok(())
}

pub struct Session {
    child: Child,
    output: BufReader<ChildStdout>,
    accounts: usize,
    pub inbox: bool,
    pub start: usize,
    pub rows: Vec<String>,
    pub status: String,
}

impl Session {
    pub fn launch() -> Self {
        let mut args = std::env::args().skip(1);
        let inbox = match args.next().as_deref() {
            None | Some("quick") => false,
            Some("inbox") => true,
            _ => panic!("Expected quick or inbox"),
        };
        let accounts = args
            .next()
            .map_or(5, |s| s.parse().expect("Specify a mock account count"));
        assert!((1..=20).contains(&accounts) && args.next().is_none());
        let exe = std::env::current_exe()
            .unwrap()
            .with_file_name(format!("veylpost-mock{}", std::env::consts::EXE_SUFFIX));
        let mut child = Command::new(exe)
            .stdin(Stdio::piped())
            .stdout(Stdio::piped())
            .spawn()
            .expect("Build veylpost-mock alongside this prototype");
        let output = BufReader::new(child.stdout.take().unwrap());
        let mut session = Self {
            child,
            output,
            accounts,
            inbox,
            start: 0,
            rows: vec![],
            status: String::new(),
        };
        session.move_by(0);
        session
    }

    pub fn move_by(&mut self, delta: i32) {
        let (op, count) = if self.inbox {
            ("list", PAGE)
        } else {
            ("preview", 3)
        };
        self.start = (self.start as i32 + delta).clamp(0, (TOTAL - PAGE) as i32) as usize;
        writeln!(
            self.child.stdin.as_mut().unwrap(),
            "v1 {op} {} {}",
            self.accounts,
            self.start
        )
        .unwrap();
        self.rows.clear();
        for _ in 0..count {
            let mut line = String::new();
            assert!(
                self.output.read_line(&mut line).unwrap() > 0,
                "Mock exited early"
            );
            self.rows.push(line.trim_end().into());
        }
        self.status = if self.inbox {
            format!(
                "{}–{} of {TOTAL}    ·    {} accounts",
                self.start + 1,
                self.start + PAGE,
                self.accounts
            )
        } else {
            "Mock only    ·    Ctrl+Enter".into()
        };
    }

    pub fn simulate(&mut self, text: &str) {
        self.status = if text.trim().is_empty() {
            "Write a reply first".into()
        } else {
            format!(
                "Mock only    ·    {} bytes, {} lines",
                text.len(),
                text.lines().count()
            )
        };
    }
}

impl Drop for Session {
    fn drop(&mut self) {
        drop(self.child.stdin.take());
        let _ = self.child.wait();
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn all_rows_have_a_distinct_account_and_id_pair() {
        for n in [1, 5, 10, 20] {
            let rows: std::collections::HashSet<_> = (0..TOTAL)
                .step_by(PAGE)
                .flat_map(|offset| response(&format!("v1 list {n} {offset}")).unwrap())
                .collect();
            assert_eq!(rows.len(), TOTAL);
        }
        assert_eq!(key(0, 5).id, key(1, 5).id);
        assert_ne!(key(0, 5), key(1, 5));
    }

    #[test]
    fn pipe_returns_only_requested_rows() {
        let mut buf = Vec::new();
        serve(&b"v1 preview 1 0\nv1 list 20 990\n"[..], &mut buf).unwrap();
        let text = String::from_utf8(buf).unwrap();
        assert!(text.contains("Zoë") && text.contains("Studio 20"));
        assert_eq!(text.lines().count(), 3 + PAGE);
    }

    #[test]
    fn rejects_bad_requests() {
        for q in [
            "v2 list 5 0",
            "v1 list 0 0",
            "v1 list 5 991",
            "v1 list 21 0",
            "v1 send 1 0",
            "v1 preview 1 1 extra",
        ] {
            assert!(response(q).is_none());
        }
    }
}
