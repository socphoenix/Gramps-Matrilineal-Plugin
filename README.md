# Matrilineal Ancestry — Gramps add-on

A Gramps 6.0+ text report that starts with the selected/active person and follows
the mother recorded in each person's **main-parent family**.

## Install

1. Close Gramps.
2. Create a folder named `MatrilinealAncestry` in your Gramps 6 plugin folder.
   Typical Linux location: `~/.local/share/gramps/gramps60/plugins/MatrilinealAncestry/`
   (The exact user plugin directory varies by operating system and installation.)
3. Copy both `matrilineal_ancestry.gpr.py` and `matrilineal_ancestry.py` into it.
4. Restart Gramps. Look under **Reports → Text Reports → Matrilineal Ancestry**.

## Use

Choose the person in the report options (defaults to the active person), then
generate the report. It lists the starting person as Generation 1, their mother
as Generation 2, maternal grandmother as Generation 3, and so on.

The report uses only the main-parent family link. If a mother is not recorded
there, the line ends; it does not search alternate families or infer parentage.
A cycle check and 250-generation safety limit prevent runaway traversal.

## Compatibility / testing

Targets Gramps 6.0. 



Code from OpenAI/ChatGPT
