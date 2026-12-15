**Changed:**

* Changed ``preparationProcedure.description`` of electrodes, cells and electrolytes to ``preparationProcedure.steps``, since it is a list with one item per step. This is a breaking change; run ``mdstools update`` to migrate existing files.
