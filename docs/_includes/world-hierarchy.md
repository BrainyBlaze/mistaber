<!--
  Canonical World Hierarchy Diagram
  Include in other docs with: {% include "world-hierarchy.md" %}

  This diagram shows the Kripke world structure for Mistaber's
  multi-world halachic reasoning system.
-->

```mermaid
graph TD
    base["base<br/><small>Shulchan Aruch</small>"]
    base --> mechaber["mechaber<br/><small>Sefardi (R' Yosef Karo)</small>"]
    base --> rema["rema<br/><small>Ashkenazi (R' Moshe Isserles)</small>"]
    base --> gra["gra<br/><small>Vilna Gaon</small>"]
    mechaber --> sefardi_yo["sefardi_yo<br/><small>Yalkut Yosef</small>"]
    rema --> ashk_mb["ashk_mb<br/><small>Mishnah Berurah</small>"]
    rema --> ashk_ah["ashk_ah<br/><small>Aruch HaShulchan</small>"]
    gra --> ashk_ah

    style base fill:#e1f5fe,stroke:#0288d1,stroke-width:2px
    style mechaber fill:#fff3e0,stroke:#f57c00,stroke-width:2px
    style rema fill:#f3e5f5,stroke:#7b1fa2,stroke-width:2px
    style gra fill:#e8f5e9,stroke:#388e3c,stroke-width:2px
    style sefardi_yo fill:#fff3e0,stroke:#f57c00,stroke-width:1px
    style ashk_mb fill:#f3e5f5,stroke:#7b1fa2,stroke-width:1px
    style ashk_ah fill:#fce4ec,stroke:#c2185b,stroke-width:1px
```

**World Descriptions:**

| World | Authority | Tradition | Inherits From |
|-------|-----------|-----------|---------------|
| `base` | Shulchan Aruch (shared) | Universal | Root |
| `mechaber` | R' Yosef Karo | Sefardi | base |
| `rema` | R' Moshe Isserles | Ashkenazi | base |
| `gra` | Vilna Gaon | GRA followers | base |
| `sefardi_yo` | R' Ovadia Yosef | Modern Sefardi | mechaber |
| `ashk_mb` | Chofetz Chaim | Litvish Ashkenazi | rema |
| `ashk_ah` | R' Epstein | Russian/Lithuanian | rema, gra |

**Inheritance Rules:**

- Child worlds inherit all assertions from parent worlds
- Overrides in child worlds take precedence over inherited assertions
- `ashk_ah` has diamond inheritance from both `rema` and `gra`
- Rules scoped to `base` propagate to ALL worlds
