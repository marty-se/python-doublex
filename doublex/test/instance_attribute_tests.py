# -*- mode:python; coding:utf-8; tab-width:4 -*-

from unittest import TestCase

from hamcrest import is_

from doublex import ProxySpy, Spy, Stub, assert_that, called


class Collaborator(object):
    def __init__(self):
        self.callback = lambda value: value * 2


class InstanceCallableTests(TestCase):
    def test_stub_instance_callable(self):
        with Stub(Collaborator()) as stub:
            stub.callback(1).returns('stubbed')

        assert_that(stub.callback(1), is_('stubbed'))

    def test_spy_instance_callable(self):
        spy = Spy(Collaborator())

        spy.callback(1)

        assert_that(spy.callback, called().with_args(1).times(1))

    def test_proxyspy_instance_callable(self):
        spy = ProxySpy(Collaborator())

        assert_that(spy.callback(2), is_(4))
        assert_that(spy.callback, called().with_args(2).times(1))

    def test_instance_callable_signature_is_checked(self):
        spy = Spy(Collaborator())

        with self.assertRaises(TypeError):
            spy.callback(1, 2)
