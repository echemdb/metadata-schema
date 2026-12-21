**Added:**

* Added ``preparationProcedure`` to the components of the electrolyte and of the atmosphere to describe what was done to a chemical before it was used, such as drying, distilling, purifying or synthesizing it. (#51)

**Changed:**

* Changed ``preparationProcedure`` of electrodes, electrolytes and the electrochemical cell to one shared slot, which components use as well. Existing files stay valid. (#51)
* Changed the sources of electrodes and of components to the class ``MaterialSource``, which replaces ``ElectrodeSource`` and ``ComponentSource``. It is a ``ProductSource`` with the ``purity`` as supplied. Existing files stay valid, but code that imports the pydantic models ``ElectrodeSource`` or ``ComponentSource`` has to use ``MaterialSource``. (#51)

**Removed:**

* Removed ``refinement`` from ``Purity`` and from the source of components. Use ``preparationProcedure.steps`` of the component or electrode instead. This is a breaking change; run ``mdstools update`` to move each refinement to a step of the ``preparationProcedure``. (#51)
* Removed ``quality`` from the source of components. Use ``source.purity.grade`` instead. This is a breaking change; run ``mdstools update`` to move it to ``source.purity.grade``, or to ``source.comment`` if a different grade is already given. (#51)
