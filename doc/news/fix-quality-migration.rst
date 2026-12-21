**Fixed:**

* Fixed the 0.12.0 migration of ``source.quality`` of a component without ``manufacturer`` or ``supplier``, such as water purified in the lab. Its quality now moves to the ``purity.grade`` of the component, i.e., its purity after the ``preparationProcedure``, instead of ``source.purity.grade``, the purity as supplied.
* Fixed the 0.12.0 migration turning a ``refinement`` that says the material was used "as received" into a step of the ``preparationProcedure``. Such refinements are now dropped.
