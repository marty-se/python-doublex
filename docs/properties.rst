.. index::
   single:  Properties

.. _properties:

Properties
==========

**doublex** supports stub and spy properties in a pretty easy way in relation to other
frameworks like python-mock.

That requires two constraints:

* It does not support "free" doubles. ie: you must give a collaborator in the constructor.
* collaborator must be a new-style class. See the next example.


Stubbing properties
-------------------


.. sourcecode:: python

   from doublex import Spy, assert_that, is_

   with Spy(Collaborator) as spy:
       spy.prop = 2  # stubbing 'prop' value

   assert_that(spy.prop, is_(2))  # double property getter invoked


Spying properties
-----------------

Continuing previous example:


.. sourcecode:: python

   from doublex import Spy, assert_that, never
   from doublex import property_got, property_set

   class Collaborator(object):
       @property
       def prop(self):
           return 1

       @prop.setter
       def prop(self, value):
           pass

   spy = Spy(Collaborator)
   value = spy.prop

   assert_that(spy, property_got('prop'))  # property 'prop' was read.

   spy.prop = 4
   spy.prop = 5
   spy.prop = 5

   assert_that(spy, property_set('prop'))  # was set to any value
   assert_that(spy, property_set('prop').to(4))
   assert_that(spy, property_set('prop').to(5).times(2))
   assert_that(spy, never(property_set('prop').to(6)))


Doubling other descriptors
--------------------------

Only properties and namedtuple fields are doubled as properties by default. Use
``AttributeFactory.register()`` to do the same with other descriptors, like
``functools.cached_property`` or the ones provided by third-party libraries:


.. sourcecode:: python

   from functools import cached_property
   from doublex import AttributeFactory, Stub, assert_that, is_

   class Collaborator(object):
       @cached_property
       def prop(self):
           return 1

   AttributeFactory.register(cached_property)

   with Stub(Collaborator) as stub:
       stub.prop.returns(2)

   assert_that(stub.prop, is_(2))

   AttributeFactory.unregister(cached_property)


The type is matched exactly, so subclasses must be registered too. If the type can not be
imported, its name may be given instead, ie: ``register('cached_property')``.

Registrations are global, so it is usually best to do them once, before running the tests.

To double the attribute as something else than a property, give a factory. It is called with
the double and the attribute name, and returns the attribute to set on the double:


.. sourcecode:: python

   AttributeFactory.register(cached_property, lambda double, name: Stub())


Mocking properties
------------------

Getting property:


.. sourcecode:: python

   from doublex import Mock, assert_that, verify

   with Mock(Collaborator) as mock:
       mock.prop

   mock.prop

   assert_that(mock, verify())


Setting property:


.. sourcecode:: python

   from doublex import Mock, assert_that, verify

   with Mock(Collaborator) as mock:
       mock.prop = 5

   mock.prop = 5

   assert_that(mock, verify())


Using matchers:


.. sourcecode:: python

   from hamcrest import all_of, greater_than, less_than
   from doublex import Mock, assert_that, verify

   with Mock(Collaborator) as mock:
       mock.prop = all_of(greater_than(8), less_than(12))

   mock.prop = 10

   assert_that(mock, verify())



.. Local Variables:
..  coding: utf-8
..  mode: rst
..  mode: flyspell
..  ispell-local-dictionary: "american"
..  fill-columnd: 90
.. End:
