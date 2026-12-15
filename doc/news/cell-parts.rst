**Added:**

* Added the shared classes ``Part``, ``PartComponent`` and ``PartComponentSource`` to describe the parts of a cell or of an electrolyte container, the materials each part is made of (``components[].material``, as named in the source), and where they come from (``components[].source``). (#128)

**Changed:**

* Changed ``system.electrochemicalCell.components`` to ``system.electrochemicalCell.parts``. Each part has a ``name``, a generic ``type`` (such as vessel, seal, capillary), a ``description`` and a list of ``components``, one for each material. The former ``part`` field becomes ``type``. This is a breaking change; run ``mdstools update`` to migrate existing files. (#128)
* Changed ``system.electrolyte.electrolyteContainer.components`` to ``system.electrolyte.electrolyteContainer.parts``, using the same ``Part`` class as the cell, so that each vessel in which the electrolyte was prepared or stored lists its materials. This is a breaking change; run ``mdstools update`` to migrate existing files. (#128)
* Changed the description of ``system.electrochemicalCell.source.url``: it holds the publication that describes the cell, preferably as a DOI link, or the product page of a commercial cell. (#128)

**Removed:**

* Removed the classes ``ElectrochemicalCellComponent`` and ``ElectrolyteContainerComponent``, replaced by ``Part`` and ``PartComponent``. (#128)
