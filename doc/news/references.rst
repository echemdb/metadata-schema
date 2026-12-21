**Added:**

* Added ``system.electrochemicalCell.references``, a list of the DOI URLs of the publications that describe the cell. ``system.electrochemicalCell.source.url`` is now only for the product page or technical documentation of a commercial cell.

**Changed:**

* Changed ``preparationProcedure.url`` (electrodes, electrolyte and electrochemical cell) and ``experimental.url`` to the list ``references``, so that an object can cite several publications. This is a breaking change; run ``mdstools update`` to migrate existing files. The migration also moves a DOI URL in ``system.electrochemicalCell.source.url`` to ``system.electrochemicalCell.references``.
