import gdb
import gdb.printing as printing

import traceback
import re

class CustomPrettyPrinter(printing.PrettyPrinter):
    _custom_pretty_printers = {}
    _custom_regex_printers = []

    def __init_subclass__(cls):
        """
        Automatically registers the pretty printer when a class is derived from this
        """
        if (not getattr(cls, "type", None) and not getattr(cls, "regex", None)) or not callable(getattr(cls, "to_string", None)):
            raise TypeError("Pretty printer must define a `to_string()` function and either a 'regex' or a 'type' attribute")
        CustomPrettyPrinter.insert_custom_type(cls)

    def __init__(self):
        super.__init__(getattr(type(self), 'type', getattr(self, 'regex', None)))

    @staticmethod
    def custom_type(val):
        if val.type.tag is None:
            return None

        cls = CustomPrettyPrinter._custom_pretty_printers.get(val.type.tag, None)

        if cls is not None:
            return cls(val)

        for pp in CustomPrettyPrinter._custom_regex_printers:
            if pp[0].match(val.type.tag):
                return pp[1](val)

        return None

    @staticmethod
    def insert_custom_type(cls):
        if getattr(cls, 'type', None):
            CustomPrettyPrinter._custom_pretty_printers[cls.type] = cls
        elif getattr(cls, 'regex', None):
            CustomPrettyPrinter._custom_regex_printers.append([cls.regex, cls])

    def display_hint(self):
        return getattr(self, 'hint', None)

gdb.pretty_printers.append(CustomPrettyPrinter.custom_type)

class AutoPtr(CustomPrettyPrinter):
    regex = re.compile('^QScopedPointer<.*>$')

    def __init__(self, val):
        self.val = val

    def to_string(self):
        ptr = self.val['d']
        if ptr == 0:
            return '<nullptr>'
        inner_type = self.val.type.template_argument(0).tag
        return f"QScopedPointer<{inner_type}>{{{ptr}}}"

class SharedPtr(CustomPrettyPrinter):
    regex = re.compile('^boost::shared_ptr<.*>$')
    subst_regex = re.compile('^boost::shared_ptr<(.*)>::element_type')

    def __init__(self, val):
        self.val = val

    def to_string(self):
        ptr = self.val['px']
        control_block = self.val['pn']['pi_'].dereference()
        weak_count = control_block['weak_count_']['_M_i']
        if ptr == 0:
            return f'<nullptr|{weak_count}>'
        inner_type = self.val.type.template_argument(0).tag
        use_count = control_block['use_count_']['_M_i']
        dtype = ptr.dereference().dynamic_type.pointer()
        dtype = SharedPtr.subst_regex.sub('\\1', dtype.__str__())
        return f"shared_ptr<{inner_type}>{{{use_count},{weak_count}}}{{({dtype}){ptr}}}"

class WeakPtr(CustomPrettyPrinter):
    regex = re.compile('^boost::weak_ptr<.*>$')

    def __init__(self, val):
        self.val = val

    def to_string(self):
        ptr = self.val['px']
        control_block = self.val['pn']['pi_'].dereference()
        weak_count = control_block['weak_count_']['_M_i']
        if ptr == 0:
            return f'<nullptr|{weak_count}>'
        inner_type = self.val.type.template_argument(0).tag
        use_count = control_block['use_count_']['_M_i']
        return f"weak_ptr<{inner_type}>{{{use_count},{weak_count}}}{{{ptr}}}"


class QString(CustomPrettyPrinter):
    type="QString"
    hint="string"

    def __init__(self, val):
        self.val = val

    def to_string(self):
        try:
            size = self.val['d']['size'] / 2
            data = self.val['d']['data']
            wchar_t = gdb.lookup_type("wchar_t").pointer()
            data = data.cast(wchar_t)
            return data.string(length=size, encoding="utf-16", errors="ignore")
        except Exception:
            return "<Invalid Qstring>"
