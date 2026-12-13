use iced::{
    Element, Event, Fill, Font, Size, Task, Theme, event,
    keyboard::{self, Key, key::Named},
    widget::{button, column, container, operation, row, space, text, text_editor},
    window,
};
use veylpost_mock::{DRAFT, FONT, PAGE, SIZE_INBOX, SIZE_QUICK, Session};

struct App {
    mail: Session,
    dark: bool,
    draft: text_editor::Content,
}

#[derive(Debug, Clone)]
enum Msg {
    Theme,
    Move(i32),
    Edit(text_editor::Action),
    Simulate,
    Close,
    Tab(bool),
}

fn main() -> iced::Result {
    let inbox = std::env::args().nth(1).as_deref() == Some("inbox");
    let (w, h) = if inbox { SIZE_INBOX } else { SIZE_QUICK };
    iced::application(
        move || {
            let focus = if inbox {
                Task::none()
            } else {
                operation::focus("editor")
            };
            (
                App {
                    mail: Session::launch(),
                    dark: false,
                    draft: text_editor::Content::with_text(DRAFT),
                },
                focus,
            )
        },
        update,
        view,
    )
    .title("Veylpost")
    .default_font(Font::with_name(FONT))
    .window(window::Settings {
        size: Size::new(w as f32, h as f32),
        min_size: Some(if inbox {
            Size::new(680., 540.)
        } else {
            Size::new(520., 320.)
        }),
        ..Default::default()
    })
    .theme(|app: &App| if app.dark { Theme::Dark } else { Theme::Light })
    .subscription(|_| {
        event::listen_with(|event, _, _| {
            let Event::Keyboard(keyboard::Event::KeyPressed {
                key: Key::Named(key),
                modifiers,
                ..
            }) = event
            else {
                return None;
            };
            match key {
                Named::F6 => Some(Msg::Theme),
                Named::Escape => Some(Msg::Close),
                Named::Tab => Some(Msg::Tab(modifiers.shift())),
                Named::PageDown => Some(Msg::Move(PAGE as i32)),
                Named::PageUp => Some(Msg::Move(-(PAGE as i32))),
                Named::ArrowDown => Some(Msg::Move(1)),
                Named::ArrowUp => Some(Msg::Move(-1)),
                Named::Enter if modifiers.control() => Some(Msg::Simulate),
                _ => None,
            }
        })
    })
    .run()
}

fn update(app: &mut App, msg: Msg) -> Task<Msg> {
    match msg {
        Msg::Theme => app.dark = !app.dark,
        Msg::Move(d) if app.mail.inbox => app.mail.move_by(d),
        Msg::Edit(action) => app.draft.perform(action),
        Msg::Simulate if !app.mail.inbox => app.mail.simulate(&app.draft.text()),
        Msg::Close => return iced::exit(),
        Msg::Tab(true) => return operation::focus_previous(),
        Msg::Tab(false) => return operation::focus_next(),
        _ => {}
    }
    Task::none()
}

fn view(app: &App) -> Element<'_, Msg> {
    let mail = &app.mail;
    let heading = if mail.inbox {
        "Veylpost    /    Inbox"
    } else {
        "Veylpost    /    Quick reply"
    };
    let header = row![
        text(heading).size(21),
        space::horizontal(),
        button("◐   Theme   F6").on_press(Msg::Theme)
    ]
    .align_y(iced::Center);
    let mut body = column![].spacing(6).height(Fill);
    for line in &mail.rows {
        body = body.push(container(text(line.as_str()).size(16)).center_y(Fill));
    }
    if !mail.inbox {
        body = body.push(
            text_editor(&app.draft)
                .id("editor")
                .font(Font::with_name(FONT))
                .size(16)
                .padding(10)
                .height(iced::Length::FillPortion(5))
                .key_binding(|p| {
                    if p.modifiers.control() && p.key == Key::Named(Named::Enter) {
                        None
                    } else {
                        text_editor::Binding::from_key_press(p)
                    }
                })
                .on_action(Msg::Edit),
        );
    }
    let actions = if mail.inbox {
        row![
            button("←   Prev").on_press(Msg::Move(-10)),
            button("Next   →").on_press(Msg::Move(10))
        ]
    } else {
        row![
            button("Cancel").on_press(Msg::Close),
            button("Simulate   →").on_press(Msg::Simulate)
        ]
    };
    let footer = row![
        text(mail.status.as_str()).size(14),
        space::horizontal(),
        actions.spacing(10)
    ]
    .align_y(iced::Center);
    container(column![header, body, footer].spacing(16))
        .padding(20)
        .width(Fill)
        .height(Fill)
        .into()
}
