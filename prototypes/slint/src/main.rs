use slint::{ComponentHandle, ModelRc, SharedString, VecModel};
use std::{cell::RefCell, rc::Rc};
use veylpost_mock::{DRAFT, SIZE_INBOX, SIZE_QUICK, Session};

slint::slint! {
    #[edition = "1.19"]
    import { Button, TextEdit, Palette } from "std-widgets.slint";
    export component Mail inherits Window {
        title: "Veylpost";
        in property <bool> inbox;
        in property <[string]> rows;
        in property <string> status;
        in-out property <string> draft;
        private property <bool> dark;
        callback action(int);
        callback close-window();
        default-font-family: "DejaVu Sans";
        default-font-size: 16px;
        background: dark ? #18202a : #fafbfc;
        private property <color> ink: dark ? #f1f4f8 : #17212b;
        min-width: inbox ? 680px : 520px;
        min-height: inbox ? 540px : 320px;
        forward-focus: keys;

        function toggle() {
            root.dark = !root.dark;
            Palette.color-scheme = root.dark ? ColorScheme.dark : ColorScheme.light;
        }
        init => { Palette.color-scheme = ColorScheme.light; }
        public function focus-inbox() { keys.focus(); }
        keys := FocusScope {
            capture-key-pressed(e) => {
                if e.text == Key.F6 { root.toggle(); return accept; }
                if e.text == Key.Escape { root.close-window(); return accept; }
                if root.inbox {
                    if e.text == Key.PageDown { root.action(10); return accept; }
                    if e.text == Key.PageUp { root.action(-10); return accept; }
                    if e.text == Key.DownArrow { root.action(1); return accept; }
                    if e.text == Key.UpArrow { root.action(-1); return accept; }
                } else if e.text == Key.Return && e.modifiers.control {
                    root.action(0); return accept;
                }
                return reject;
            }
            VerticalLayout {
                padding: 20px; spacing: 16px;
                HorizontalLayout {
                    height: 34px;
                    Text { text: root.inbox ? "Veylpost    /    Inbox" : "Veylpost    /    Quick reply"; color: root.ink; font-size: 21px; vertical-alignment: center; }
                    Button { text: "◐   Theme   F6"; clicked => { root.toggle(); } }
                }
                VerticalLayout {
                    spacing: 6px;
                    for line in root.rows : Text {
                        text: line; color: root.ink; vertical-alignment: center;
                        vertical-stretch: 1; overflow: elide;
                    }
                    if !root.inbox : TextEdit {
                        text <=> root.draft;
                        vertical-stretch: 5;
                        accessible-label: "Reply";
                        init => { self.focus(); }
                    }
                }
                HorizontalLayout {
                    height: 34px; spacing: 10px;
                    Text {
                        text: root.status; color: root.ink; font-size: 14px; vertical-alignment: center;
                        accessible-role: text;
                        accessible-live-region: polite;
                    }
                    Button { text: root.inbox ? "←   Prev" : "Cancel"; clicked => {
                        if root.inbox { root.action(-10); } else { root.close-window(); }
                    } }
                    Button { text: root.inbox ? "Next   →" : "Simulate   →"; primary: true;
                        clicked => { root.action(root.inbox ? 10 : 0); }
                    }
                }
            }
        }
    }
}

fn render(ui: &Mail, mail: &Session) {
    ui.set_status(mail.status.as_str().into());
    ui.set_rows(ModelRc::new(VecModel::from(
        mail.rows.iter().map(SharedString::from).collect::<Vec<_>>(),
    )));
}

fn main() -> Result<(), slint::PlatformError> {
    let mail = Session::launch();
    let ui = Mail::new()?;
    ui.set_inbox(mail.inbox);
    ui.set_draft(DRAFT.into());
    let (w, h) = if mail.inbox { SIZE_INBOX } else { SIZE_QUICK };
    ui.window()
        .set_size(slint::LogicalSize::new(w as f32, h as f32));
    render(&ui, &mail);
    let mail = Rc::new(RefCell::new(mail));
    let weak = ui.as_weak();
    let session = Rc::downgrade(&mail);
    ui.on_action(move |d| {
        let ui = weak.unwrap();
        let session = session.upgrade().unwrap();
        let mut mail = session.borrow_mut();
        if mail.inbox {
            mail.move_by(d)
        } else {
            mail.simulate(ui.get_draft().as_str())
        }
        render(&ui, &mail);
    });
    ui.on_close_window(|| slint::quit_event_loop().unwrap());
    ui.show()?;
    if ui.get_inbox() {
        ui.invoke_focus_inbox();
    }
    slint::run_event_loop()
}
