# -*- mode:python; coding:utf-8; tab-width:4 -*-

from unittest import TestCase

from hamcrest import is_

from doublex import Spy, Stub, assert_that, called, property_got, property_set
from doublex.internal import AttributeFactory, Property


class memoized_property(object):
    """A non-data descriptor in the style of SQLAlchemy's ``memoized_property``.

    It defines ``__get__`` but neither ``__set__`` nor ``__delete__``, so
    ``inspect.ismethoddescriptor()`` reports it as a method and
    ``isinstance(attr, property)`` is False.
    """

    def __init__(self, fget):
        self.fget = fget

    def __get__(self, obj, cls=None):
        if obj is None:
            return self
        value = obj.__dict__[self.fget.__name__] = self.fget(obj)
        return value


class Collaborator(object):
    @memoized_property
    def custom(self):
        return 'real value'

    def method(self):
        return 'real method'


class CustomDescriptorTests(TestCase):
    def setUp(self):
        AttributeFactory.register('memoized_property', Property)

    def tearDown(self):
        AttributeFactory.typemap.pop('memoized_property', None)

    def test_stub_can_stub_custom_descriptor(self):
        with Stub(Collaborator) as stub:
            stub.custom.returns('stubbed')

        assert_that(stub.custom, is_('stubbed'))

    def test_spy_records_custom_descriptor_get(self):
        spy = Spy(Collaborator)

        spy.custom

        assert_that(spy, property_got('custom'))

    def test_spy_records_custom_descriptor_set(self):
        spy = Spy(Collaborator)

        spy.custom = 'assigned'

        assert_that(spy, property_set('custom'))

    def test_methods_are_unaffected_by_registration(self):
        spy = Spy(Collaborator)

        spy.method()

        assert_that(spy.method, called())


class UnregisteredCustomDescriptorTests(TestCase):
    def test_unregistered_descriptor_keeps_actual_attribute_behaviour(self):
        stub = Stub(Collaborator)

        stub.custom = 'plain attribute'

        assert_that(stub.custom, is_('plain attribute'))


class ReadOnlyPropertyTests(TestCase):
    def test_read_only_property_can_not_be_set(self):
        class ReadOnlyCollaborator(object):
            @property
            def value(self):
                return 1

        with self.assertRaises(AttributeError):
            with Stub(ReadOnlyCollaborator) as stub:
                stub.value = 2
