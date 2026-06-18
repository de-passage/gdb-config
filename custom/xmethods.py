# vim: foldmethod=marker
import gdb
import gdb.xmethod
import re

class CustomXMethod(gdb.xmethod.XMethod):
    def __init_subclass__(cls):
        if not getattr(cls, 'method_name', None) or not getattr(cls, 'worker', None):
            raise TypeError("CustomXMethod must declare the `method_name' and `worker` attributes")

    def __init__(self):
        self.method_name = getattr(type(self),'method_name')
        self.worker = getattr(type(self),'worker')
        gdb.xmethod.XMethod.__init__(self, self.method_name)

    def get_worker(self, method_name):
        if method_name == self.method_name:
            return self.worker()

# {{{1 boost::shared_ptr<...>
class BoostSharedPtrWorker_deref(gdb.xmethod.XMethodWorker):
    def get_arg_types(self):
        return None

    def get_result_type(self, obj, args):
        return obj.type.template_argument(0)

    def __call__(self, obj):
        ptr = obj['px']
        dtype = ptr.dereference().dynamic_type.pointer()
        if dtype is not None:
            ptr = ptr.cast(dtype)
        return ptr.dereference()

class BoostSharedPtr_deref(CustomXMethod):
    worker=BoostSharedPtrWorker_deref
    method_name='operator*'
class BoostSharedPtr_deref_access(CustomXMethod):
    worker=BoostSharedPtrWorker_deref
    method_name='operator->'

class BoostSharedPtrMatcher(gdb.xmethod.XMethodMatcher):

    def __init__(self):
        gdb.xmethod.XMethodMatcher.__init__(self, 'boost::shared_ptr Matcher')
        self.methods = [BoostSharedPtr_deref(),BoostSharedPtr_deref_access()]

    def match(self, class_type, method_name):
        try:
            if not re.match('^boost::(weak|shared)_ptr<.*>$', class_type.tag):
                return None

            workers = []
            for method in self.methods:
                if method.enabled:
                    worker = method.get_worker(method_name)
                    if worker:
                        workers.append(worker)

            return workers

        except Exception as err:
            print("ERROR: ", err)
            return None

gdb.xmethod.register_xmethod_matcher(None, BoostSharedPtrMatcher())

# {{{1 QScopedPointer
class QScopedPointerWorker_deref(gdb.xmethod.XMethodWorker):
    def get_arg_types(self):
        return None

    def get_result_type(self, obj, args):
        return obj.type.template_argument(0)

    def __call__(self, obj):
        return obj['d'].dereference()

class QScopedPointer_deref(CustomXMethod):
    worker=QScopedPointerWorker_deref
    method_name='operator*'
class QScopedPointer_deref_access(CustomXMethod):
    worker=QScopedPointerWorker_deref
    method_name='operator->'

class QScopedPointerMatcher(gdb.xmethod.XMethodMatcher):

    def __init__(self):
        gdb.xmethod.XMethodMatcher.__init__(self, 'QScopedPointer Matcher')
        self.methods = [QScopedPointer_deref(),QScopedPointer_deref_access()]

    def match(self, class_type, method_name):
        try:
            if not re.match('^QScopedPointer<.*>$', class_type.tag):
                return None

            workers = []
            for method in self.methods:
                if method.enabled:
                    worker = method.get_worker(method_name)
                    if worker:
                        workers.append(worker)

            return workers

        except Exception as err:
            print("ERROR: ", err)
            return None

gdb.xmethod.register_xmethod_matcher(None, QScopedPointerMatcher())
