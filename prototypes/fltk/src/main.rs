use fltk::{
    app,
    button::Button,
    enums::{Align, Color, Event, Font, FrameType, Key, Shortcut},
    frame::Frame,
    group::Flex,
    prelude::*,
    text::{TextBuffer, TextEditor, WrapMode},
    window::Window,
};
use veylpost_mock::{DRAFT, FONT, SIZE_INBOX, SIZE_QUICK, Session};

#[derive(Clone, Copy)]
enum Action {
    Theme,
    Close,
    Move(i32),
    Simulate,
}

fn shortcut(inbox: bool) -> Option<Action> {
    match app::event_key() {
        Key::F6 => Some(Action::Theme),
        Key::Escape => Some(Action::Close),
        Key::Down if inbox => Some(Action::Move(1)),
        Key::Up if inbox => Some(Action::Move(-1)),
        Key::PageDown if inbox => Some(Action::Move(10)),
        Key::PageUp if inbox => Some(Action::Move(-10)),
        Key::Enter if !inbox && app::is_event_ctrl() => Some(Action::Simulate),
        _ => None,
    }
}

fn label(text: &str, size: i32) -> Frame {
    let mut frame = Frame::default().with_label(text);
    frame.set_align(Align::Left | Align::Inside | Align::Clip);
    frame.set_label_size(size);
    frame
}

fn main() {
    let mut mail = Session::launch();
    let inbox = mail.inbox;
    let app = app::App::default().with_scheme(app::Scheme::Gtk);
    Font::set_font(Font::Helvetica, FONT);
    app::set_font_size(16);
    let (s, r) = app::channel::<Action>();
    let (w, h) = if inbox { SIZE_INBOX } else { SIZE_QUICK };
    let mut win = Window::default()
        .with_size(w as i32, h as i32)
        .with_label("Veylpost");
    let mut layout = Flex::default_fill().column();
    layout.set_margin(20);
    layout.set_pad(16);
    let mut head = Flex::default().row();
    label(
        if inbox {
            "Veylpost    /    Inbox"
        } else {
            "Veylpost    /    Quick reply"
        },
        21,
    );
    let mut theme = Button::default().with_label("◐   Theme   F6");
    theme.emit(s, Action::Theme);
    head.fixed(&theme, 145);
    head.end();
    layout.fixed(&head, 34);

    let mut body = Flex::default().column();
    body.set_pad(6);
    let mut rows: Vec<_> = mail
        .rows
        .iter()
        .map(|line| {
            let f = label(line, 16);
            if !inbox {
                body.fixed(&f, 26)
            }
            f
        })
        .collect();
    let mut editor = if inbox {
        None
    } else {
        let mut field = TextEditor::default();
        let mut buf = TextBuffer::default();
        buf.set_text(DRAFT);
        field.set_buffer(buf);
        field.set_frame(FrameType::ThinDownBox);
        field.set_text_font(Font::Helvetica);
        field.set_text_size(16);
        field.wrap_mode(WrapMode::AtBounds, 0);
        // FLTK's default Enter binding also inserts a newline with Ctrl held.
        field.add_key_binding(Key::Enter, Shortcut::Ctrl, |_, _| {
            app::Sender::get().send(Action::Simulate);
            1
        });
        field.handle(move |_, e| {
            if e == Event::KeyDown
                && let Some(action) = shortcut(false)
            {
                s.send(action);
                return true;
            }
            false
        });
        Some(field)
    };
    body.end();

    let mut foot = Flex::default().row();
    foot.set_pad(10);
    let mut status = label(&mail.status, 14);
    let mut back = Button::default().with_label(if inbox { "←   Prev" } else { "Cancel" });
    back.emit(
        s,
        if inbox {
            Action::Move(-10)
        } else {
            Action::Close
        },
    );
    foot.fixed(&back, 92);
    let mut next = Button::default().with_label(if inbox {
        "Next   →"
    } else {
        "Simulate   →"
    });
    next.emit(
        s,
        if inbox {
            Action::Move(10)
        } else {
            Action::Simulate
        },
    );
    foot.fixed(&next, 130);
    foot.end();
    layout.fixed(&foot, 34);
    layout.end();
    win.end();
    win.resizable(&layout);
    if inbox {
        win.size_range(680, 540, 0, 0)
    } else {
        win.size_range(520, 320, 0, 0)
    }
    win.handle(move |_, e| {
        if matches!(e, Event::KeyDown | Event::Shortcut)
            && let Some(action) = shortcut(inbox)
        {
            s.send(action);
            return true;
        }
        false
    });
    let mut dark = false;
    let palette = |dark| {
        let (bg, fg, button) = if dark {
            (
                Color::from_hex(0x18202a),
                Color::White,
                Color::from_hex(0x344055),
            )
        } else {
            (
                Color::from_hex(0xfafbfc),
                Color::from_hex(0x17212b),
                Color::from_hex(0xe2eaf5),
            )
        };
        app::set_color(
            Color::Background,
            bg.to_rgb().0,
            bg.to_rgb().1,
            bg.to_rgb().2,
        );
        app::set_color(
            Color::Foreground,
            fg.to_rgb().0,
            fg.to_rgb().1,
            fg.to_rgb().2,
        );
        app::set_color(
            Color::Background2,
            button.to_rgb().0,
            button.to_rgb().1,
            button.to_rgb().2,
        );
        app::redraw();
    };
    palette(dark);
    win.show();
    if let Some(e) = editor.as_mut() {
        e.take_focus().unwrap();
    }
    while app.wait() {
        if let Some(action) = r.recv() {
            match action {
                Action::Theme => {
                    dark = !dark;
                    palette(dark);
                }
                Action::Close => break,
                Action::Move(delta) => {
                    mail.move_by(delta);
                    for (f, row) in rows.iter_mut().zip(&mail.rows) {
                        f.set_label(row)
                    }
                }
                Action::Simulate => {
                    mail.simulate(&editor.as_ref().unwrap().buffer().unwrap().text())
                }
            }
            status.set_label(&mail.status);
        }
    }
}
