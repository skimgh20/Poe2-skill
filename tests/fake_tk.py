# -*- coding: utf-8 -*-
"""tkinter 대체 스텁 — Tk 가 없는 환경에서 UI 배선을 검사하기 위한 최소 구현.

실제 렌더링은 하지 않는다. 위젯 생성/옵션/메서드 호출이 예외 없이 이어지는지만
확인한다(샌드박스에는 Tk 가 없어 창을 띄울 수 없기 때문).
"""

import types


class TclError(Exception):
    pass


class _Var:
    def __init__(self, master=None, value=None, **kw):
        self._value = value

    def get(self):
        return self._value

    def set(self, value):
        self._value = value


class StringVar(_Var):
    def __init__(self, master=None, value="", **kw):
        super().__init__(master, value)


class IntVar(_Var):
    def __init__(self, master=None, value=0, **kw):
        super().__init__(master, value)


class BooleanVar(_Var):
    def __init__(self, master=None, value=False, **kw):
        super().__init__(master, value)


class _Widget:
    def __init__(self, master=None, **kw):
        self.master = master
        self.options = dict(kw)
        # 실제 tkinter 와 같이 master.children 은 {위젯이름: 위젯} dict 이다.
        self.children: dict = {}
        self._name = None
        self._after = []
        self._clip = ""
        self._mapped = False      # grid/pack 등으로 실제로 배치됐는지
        self._destroyed = False
        self.bindings = {}
        self._text_content = kw.get("text", "")
        if master is not None and hasattr(master, "children"):
            self._register(master)

    def _register(self, master) -> None:
        """tkinter 처럼 master.children[고유이름] = self 로 등록한다."""
        base = "!" + type(self).__name__.lower()
        name = base
        n = 1
        while name in master.children:
            n += 1
            name = f"{base}{n}"
        master.children[name] = self
        self._name = name

    # 배치
    def grid(self, *a, **k):
        self._mapped = True
        return self

    def pack(self, *a, **k):
        self._mapped = True
        return self

    def grid_forget(self):
        self._mapped = False

    def pack_forget(self):
        self._mapped = False

    def grid_remove(self):
        self._mapped = False

    def winfo_ismapped(self):
        return 1 if self._mapped else 0

    # 설정
    def configure(self, **kw):
        self.options.update(kw)
        if "text" in kw:
            self._text_content = kw["text"]

    config = configure

    def cget(self, key):
        return self.options.get(key)

    def bind(self, sequence=None, func=None, *a, **k):
        if sequence is not None:
            self.bindings[sequence] = func
        return "bind-id"

    def event_generate(self, sequence, **kw):
        """바인딩된 핸들러를 흔들어 본다(테스트용)."""
        handler = self.bindings.get(sequence)
        if handler is None:
            return None
        return handler(types.SimpleNamespace(widget=self, keysym=sequence))

    def columnconfigure(self, *a, **k):
        key = a[0] if a else None
        self.colcfg = getattr(self, "colcfg", {})
        self.colcfg[key] = dict(k)

    def rowconfigure(self, *a, **k):
        key = a[0] if a else None
        self.rowcfg = getattr(self, "rowcfg", {})
        self.rowcfg[key] = dict(k)

    def winfo_children(self):
        return list(self.children.values())

    def winfo_width(self):
        return 480

    def winfo_height(self):
        return 820

    def winfo_x(self):
        return getattr(self, "_x", 0)

    def winfo_y(self):
        return getattr(self, "_y", 0)

    def winfo_rootx(self):
        return getattr(self, "_x", 0)

    def winfo_rooty(self):
        return getattr(self, "_y", 0)

    def lift(self, *a):
        self._lifted = True

    def focus_force(self):
        pass

    def focus_set(self):
        pass

    def winfo_exists(self):
        return 0 if getattr(self, "_destroyed", False) else 1

    def destroy(self):
        self._destroyed = True
        for child in list(self.children.values()):
            try:
                child.destroy()
            except Exception:
                pass
        master = self.master
        if master is not None and hasattr(master, "children"):
            for key, value in list(master.children.items()):
                if value is self:
                    del master.children[key]

    def after(self, ms, func=None, *a):
        self._after.append((ms, func))
        return f"after-{len(self._after)}"

    def after_cancel(self, *a):
        pass

    def clipboard_get(self, *a, **k):
        if not self._clip:
            raise TclError("clipboard is empty")
        return self._clip

    def clipboard_clear(self, *a, **k):
        self._clip = ""

    def clipboard_append(self, text, *a, **k):
        self._clip += text


class Tk(_Widget):
    def __init__(self, *a, **k):
        super().__init__(None, **k)
        self._title = ""
        self._geometry = "480x820+0+0"

    def title(self, text=None):
        if text is not None:
            self._title = text
        return self._title

    def iconname(self, *a):
        pass

    def geometry(self, value=None):
        if value is not None:
            self._geometry = value
        return self._geometry

    def minsize(self, *a):
        pass

    def maxsize(self, *a):
        pass

    def attributes(self, *a, **k):
        return 1

    def protocol(self, *a, **k):
        pass

    def mainloop(self, *a, **k):
        return None

    def quit(self):
        pass

    def update(self):
        pass

    def update_idletasks(self):
        pass


class Toplevel(_Widget):
    """별도 창 스텁 — 제목/크기/닫기 프로토콜을 기록한다."""

    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self._title = ""
        self._geometry = "420x560"
        self.protocols = {}
        self._attributes = {}

    def title(self, text=None):
        if text is not None:
            self._title = text
        return self._title

    def geometry(self, value=None):
        if value is not None:
            value = str(value)
            # '+x+y' 만 오면 크기는 두고 위치만 바꾼다(실제 Tk 동작).
            if value[:1] in "+-":
                size = self._geometry.split("+")[0].split("-")[0]
                self._geometry = size + value
            else:
                self._geometry = value
            import re
            match = re.search(r"([+-]\d+)([+-]\d+)$", self._geometry)
            if match:
                self._x, self._y = int(match.group(1)), int(match.group(2))
        return self._geometry

    def minsize(self, *a):
        self._minsize = a

    def maxsize(self, *a):
        self._maxsize = a

    def resizable(self, *a):
        self._resizable = a

    def attributes(self, *a, **k):
        if len(a) >= 2:
            self._attributes[a[0]] = a[1]
        return self._attributes.get(a[0]) if a else 1

    def protocol(self, name=None, func=None):
        if name is not None:
            self.protocols[name] = func
        return self.protocols.get(name)

    def transient(self, *a):
        pass

    def withdraw(self):
        self._mapped = False

    def deiconify(self):
        self._mapped = True


class Frame(_Widget):
    pass


class LabelFrame(Frame):
    pass


class Label(_Widget):
    pass


class Button(_Widget):
    def invoke(self):
        cb = self.options.get("command")
        if cb:
            cb()


class Checkbutton(_Widget):
    def invoke(self):
        # 실제 Tk 처럼 변수 값을 뒤집고 command 를 부른다.
        var = self.options.get("variable")
        if var is not None:
            try:
                var.set(not var.get())
            except Exception:
                pass
        cb = self.options.get("command")
        if cb:
            cb()


class Radiobutton(_Widget):
    def invoke(self):
        cb = self.options.get("command")
        if cb:
            cb()


class Scale(_Widget):
    def set(self, value):
        var = self.options.get("variable")
        if var is not None:
            var.set(value)
        # 실제 Tk 의 Scale.set 은 command 도 부른다(문자열 값으로).
        cb = self.options.get("command")
        if cb:
            cb(str(value))


class Scrollbar(_Widget):
    def set(self, *a):
        pass


class Text(_Widget):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self.lines = []          # (text, tag)
        self.tags = {}
        self._state = kw.get("state", "normal")

    def insert(self, index, text, tags=None):
        self.lines.append((text, tags))

    def delete(self, *a):
        self.lines = []

    def tag_configure(self, tag, **kw):
        self.tags[tag] = kw

    def tag_add(self, *a, **k):
        pass

    def yview(self, *a):
        return (0.0, 1.0)

    def yview_moveto(self, *a):
        pass

    def yview_scroll(self, *a):
        pass

    def see(self, *a):
        pass

    def get(self, *a):
        return "".join(t for t, _tag in self.lines)

    def configure(self, **kw):
        super().configure(**kw)
        if "state" in kw:
            self._state = kw["state"]


class Entry(_Widget):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self._value = ""
        var = kw.get("textvariable")
        if var is not None:
            self._value = var.get() or ""

    def get(self):
        var = self.options.get("textvariable")
        if var is not None:
            return var.get() or ""
        return self._value

    def insert(self, index, text):
        if index in (0, "0"):
            self._value = str(text) + self._value
        else:
            self._value = self._value + str(text)
        var = self.options.get("textvariable")
        if var is not None:
            var.set(self._value)

    def delete(self, first, last=None):
        self._value = ""
        var = self.options.get("textvariable")
        if var is not None:
            var.set("")

    def focus_set(self):
        pass


class Canvas(_Widget):
    def create_line(self, *a, **k): return 1
    def create_oval(self, *a, **k): return 1
    def create_text(self, *a, **k): return 1
    def create_window(self, *a, **k): return 1
    def delete(self, *a): pass
    def bbox(self, *a): return (0, 0, 100, 100)
    def yview(self, *a): return (0.0, 1.0)
    def yview_scroll(self, *a): pass


class Listbox(_Widget):
    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self.items = []
    def insert(self, index, *items): self.items.extend(items)
    def delete(self, *a): self.items = []
    def curselection(self): return ()


class Menu(_Widget):
    """팝업 메뉴 스텁 — 항목(label/command)과 띄운 위치를 기록한다."""

    def __init__(self, master=None, **kw):
        super().__init__(master, **kw)
        self.commands = []
        self.popup_at = None

    def add_command(self, label=None, command=None, **kw):
        self.commands.append({"label": label, "command": command})

    def add_separator(self, **kw):
        self.commands.append({"label": None, "command": None})

    def tk_popup(self, x, y, *a):
        self.popup_at = (x, y)

    post = tk_popup


class OptionMenu(_Widget):
    """드롭다운 스텁 — 변수·선택지·command 를 기록한다."""

    def __init__(self, master=None, variable=None, *values, **kw):
        super().__init__(master, **kw)
        self.variable = variable
        self.values = list(values)
        self._menu = Menu(master)
        self.options["menu"] = self._menu

    def __getitem__(self, key):
        return self.options[key]

    def select(self, value):
        """실제 드롭다운에서 항목을 고른 것처럼 변수 설정 + command 호출."""
        if self.variable is not None:
            self.variable.set(value)
        cb = self.options.get("command")
        if cb:
            cb(value)


class font:
    @staticmethod
    def families(root=None):
        return ("Malgun Gothic", "Segoe UI", "DejaVu Sans", "TkDefaultFont")

    @staticmethod
    def nametofont(name):
        return None


def build_module():
    """가짜 tkinter 모듈을 만들어 돌려준다."""
    mod = types.ModuleType("tkinter")
    for obj in (Tk, Toplevel, Frame, LabelFrame, Label, Button, Checkbutton, Radiobutton,
                Scale, Scrollbar, Text, Canvas, Listbox, Entry, Menu, OptionMenu,
                StringVar, IntVar, BooleanVar, TclError):
        setattr(mod, obj.__name__, obj)
    font_mod = types.ModuleType("tkinter.font")
    font_mod.families = font.families
    font_mod.nametofont = font.nametofont
    mod.font = font_mod
    return mod, font_mod
