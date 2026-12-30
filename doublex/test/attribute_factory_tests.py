# -*- mode:python; coding:utf-8; tab-width:4 -*-

from unittest import TestCase

from hamcrest import is_

from doublex import (AttributeFactory, ProxySpy, Spy, Stub, assert_that, called,
                     property_got, property_set)
from doublex.internal import Method, Property


class Descriptor(object):
    def __init__(self, fget):
        self.fget = fget

    def __get__(self, obj, cls=None):
        if obj is None:
            return self
        return obj.__dict__.get(self.fget.__name__, self.fget(obj))

    def __set__(self, obj, value):
        obj.__dict__[self.fget.__name__] = value


def make_unrelated_type():
    class Descriptor(object):
        pass

    return Descriptor


class Collaborator(object):
    unrelated = make_unrelated_type()()

    @Descriptor
    def custom(self):
        return 'actual'

    @property
    def read_only(self):
        return 1

    def method(self):
        return 'actual'


class AttributeFactoryTestCase(TestCase):
    def register(self, attr_type, *args):
        AttributeFactory.register(attr_type, *args)
        self.addCleanup(AttributeFactory.unregister, attr_type)


class RegisteredTypeTests(AttributeFactoryTestCase):
    def setUp(self):
        self.register(Descriptor)

    def test_stub(self):
        with Stub(Collaborator) as stub:
            stub.custom.returns('stubbed')

        assert_that(stub.custom, is_('stubbed'))

    def test_stub_by_assignment(self):
        with Stub(Collaborator) as stub:
            stub.custom = 'stubbed'

        assert_that(stub.custom, is_('stubbed'))

    def test_spy_get(self):
        spy = Spy(Collaborator)

        spy.custom

        assert_that(spy, property_got('custom'))

    def test_spy_set(self):
        spy = Spy(Collaborator)

        spy.custom = 'assigned'

        assert_that(spy, property_set('custom').to('assigned'))

    def test_proxyspy_uses_collaborator(self):
        collaborator = Collaborator()
        spy = ProxySpy(collaborator)

        assert_that(spy.custom, is_('actual'))
        spy.custom = 'assigned'

        assert_that(collaborator.custom, is_('assigned'))
        assert_that(spy, property_got('custom'))
        assert_that(spy, property_set('custom').to('assigned'))

    def test_methods_are_not_affected(self):
        spy = Spy(Collaborator)

        spy.method()

        assert_that(spy.method, called())

    def test_read_only_properties_are_not_affected(self):
        spy = Spy(Collaborator)

        with self.assertRaisesRegex(AttributeError, "can't set attribute read_only"):
            spy.read_only = 2

    def test_unrelated_type_with_same_name_is_not_affected(self):
        stub = Stub(Collaborator)

        assert_that(stub.unrelated, is_(Collaborator.unrelated))


class RegistrationTests(AttributeFactoryTestCase):
    def test_unregistered_type_uses_actual_attribute(self):
        stub = Stub(Collaborator)

        assert_that(stub.custom, is_(Collaborator.custom))

    def test_register_by_name(self):
        self.register('Descriptor')
        with Stub(Collaborator) as stub:
            stub.custom.returns('stubbed')

        assert_that(stub.custom, is_('stubbed'))

    def test_type_has_precedence_over_name(self):
        self.register('Descriptor', lambda double, name: 'by name')
        self.register(Descriptor, lambda double, name: 'by type')

        assert_that(Stub(Collaborator).custom, is_('by type'))
        assert_that(Stub(Collaborator).unrelated, is_('by name'))

    def test_factory_receives_double_and_name(self):
        self.register(Descriptor, lambda double, name: (double, name))
        stub = Stub(Collaborator)

        double, name = stub.custom

        self.assertIs(double, stub)
        assert_that(name, is_('custom'))

    def test_factory_function_may_return_property(self):
        self.register(Descriptor, lambda double, name: Property(double, name))
        with Spy(Collaborator) as spy:
            spy.custom.returns('stubbed')

        assert_that(spy.custom, is_('stubbed'))
        assert_that(spy, property_got('custom'))

    def test_unregister_restores_default(self):
        AttributeFactory.register('function', lambda double, name: 'custom')
        assert_that(Stub(Collaborator).method, is_('custom'))

        AttributeFactory.unregister('function')

        self.assertIsInstance(Stub(Collaborator).method, Method)

    def test_unregister_unknown_type_raises_error(self):
        with self.assertRaises(KeyError):
            AttributeFactory.unregister(Descriptor)
