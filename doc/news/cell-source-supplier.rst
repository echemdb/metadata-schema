**Added:**

* Added ``manufacturer``, ``supplier``, ``model`` and ``lot`` to ``system.electrochemicalCell.source``, so that a commercial cell is described like the other products in the schema.
* Added ``model`` and ``url`` to the ``source`` of the electrolyte components.

**Changed:**

* Changed the sources of electrodes, electrolyte components, cells and the components of cell parts to share the class ``ProductSource`` (``manufacturer``, ``supplier``, ``model``, ``lot``, ``url``, ``comment``). ``ElectrodeSource`` and ``ComponentSource`` extend it, ``ElectrochemicalCellSource`` and ``PartComponentSource`` are replaced by it. ``Instrumentation`` uses the same ``manufacturer``, ``supplier`` and ``model`` slots. Field names are unchanged, so existing files stay valid.
