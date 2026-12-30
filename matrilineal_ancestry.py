# Matrilineal Ancestry report for Gramps 6.0+
#
# Follows the direct maternal line only:
# selected person -> mother -> maternal grandmother -> etc.
# It does not infer biological relationships; it follows the mother
# recorded in each person's main-parent family in the database.

from gramps.gen.const import GRAMPS_LOCALE as glocale
from gramps.gen.plug.report import Report, MenuReportOptions, stdoptions
from gramps.gen.plug.menu import PersonOption
from gramps.gen.plug import docgen

_ = glocale.translation.gettext


class MatrilinealAncestryOptions(MenuReportOptions):
    """Options for the Matrilineal Ancestry report."""

    def add_menu_options(self, menu):
        category = _("Report Options")

        # PersonOption stores the selected person as a Gramps ID.
        person_option = PersonOption(_("Starting Person"))
        person_option.set_help(
            _("The person whose direct maternal ancestry will be reported.")
        )
        menu.add_option(category, "pid", person_option)

        stdoptions.add_localization_option(menu, category)

    def make_default_style(self, default_style):
        font = docgen.FontStyle()
        font.set_size(18)
        font.set_type_face(docgen.FONT_SANS_SERIF)
        font.set_bold(True)
        para = docgen.ParagraphStyle()
        para.set_header_level(1)
        para.set_alignment(docgen.PARA_ALIGN_CENTER)
        para.set_font(font)
        para.set_description(_("The report title."))
        default_style.add_paragraph_style("MAT-Title", para)

        font = docgen.FontStyle()
        font.set_size(12)
        font.set_type_face(docgen.FONT_SERIF)
        para = docgen.ParagraphStyle()
        para.set_font(font)
        para.set_description(_("The report body text."))
        default_style.add_paragraph_style("MAT-Body", para)

        font = docgen.FontStyle()
        font.set_size(12)
        font.set_type_face(docgen.FONT_SANS_SERIF)
        font.set_bold(True)
        para = docgen.ParagraphStyle()
        para.set_font(font)
        para.set_description(_("A generation heading."))
        default_style.add_paragraph_style("MAT-Generation", para)


class MatrilinealAncestryReport(Report):
    """Generate a text report of the direct maternal ancestry."""

    def __init__(self, database, options_class, user):
        Report.__init__(self, database, options_class, user)

        person_option = options_class.menu.get_option_by_name("pid")
        person_id = person_option.get_value() if person_option else None

        # PersonOption returns a Gramps ID (for example, I0001), not a
        # database handle. Resolve it with get_person_from_gramps_id().
        self.person = (
            database.get_person_from_gramps_id(person_id)
            if person_id else None
        )
        if self.person is None:
            # Keep the report usable if the option is blank or stale.
            self.person = database.get_default_person()
        self.set_locale(
            options_class.menu.get_option_by_name("trans").get_value()
        )
        self.max_generations = 250

    def _paragraph(self, text, style="MAT-Body"):
        self.doc.start_paragraph(style)
        self.doc.write_text(str(text))
        self.doc.end_paragraph()

    def _person_name(self, person):
        if person is None:
            return self._("Unknown person")
        name = person.get_primary_name()
        if name:
            value = name.get_name()
            if value:
                return value
        return self._("Name not recorded")

    def _get_mother(self, person):
        """Return (mother, status); use the person's main-parent family."""
        family_handle = person.get_main_parents_family_handle()
        if not family_handle:
            return None, "no_family"
        family = self.database.get_family_from_handle(family_handle)
        if not family:
            return None, "missing_family"
        mother_handle = family.get_mother_handle()
        if not mother_handle:
            return None, "no_mother"
        mother = self.database.get_person_from_handle(mother_handle)
        if not mother:
            return None, "missing_mother"
        return mother, "ok"

    def _collect_line(self):
        """Collect a cycle-safe chain, beginning with the selected person."""
        if not self.person:
            return [], "no_start_person"

        chain = []
        seen = set()
        current = self.person
        ending = "unknown"

        for _generation in range(self.max_generations):
            handle = current.get_handle()
            if handle in seen:
                ending = "cycle"
                break
            seen.add(handle)
            chain.append(current)

            mother, status = self._get_mother(current)
            if mother is None:
                ending = status
                break
            current = mother
        else:
            ending = "limit"

        return chain, ending

    def write_report(self):
        chain, ending = self._collect_line()

        self._paragraph(self._("Matrilineal Ancestry"), "MAT-Title")
        self._paragraph(
            self._("Starting person: %s") % self._person_name(self.person)
        )
        self._paragraph(
            self._("Lineage shown: the recorded mother at each generation.")
        )
        self._paragraph("")

        if not chain:
            self._paragraph(self._("No starting person is available."))
            return

        for generation, person in enumerate(chain):
            heading = self._("Generation %d") % (generation + 1)
            self._paragraph(heading, "MAT-Generation")
            self._paragraph(self._("Name: %s") % self._person_name(person))
            gramps_id = person.get_gramps_id()
            if gramps_id:
                self._paragraph(self._("Gramps ID: %s") % gramps_id)

            gender = person.get_gender()
            gender_names = {
                0: self._("Unknown"),
                1: self._("Male"),
                2: self._("Female"),
                3: self._("Other"),
            }
            self._paragraph(
                self._("Recorded gender: %s")
                % gender_names.get(gender, self._("Unknown"))
            )
            self._paragraph("")

        endings = {
            "no_family": self._("The line stops: no main-parent family is recorded."),
            "missing_family": self._("The line stops: the main-parent family record is unavailable."),
            "no_mother": self._("The line stops: no mother is recorded in the main-parent family."),
            "missing_mother": self._("The line stops: the recorded mother cannot be found."),
            "cycle": self._("The line stops: a repeated person was detected (possible data cycle)."),
            "limit": self._("The safety limit of %d generations was reached.") % self.max_generations,
            "no_start_person": self._("No starting person is available."),
        }
        self._paragraph(self._("End of maternal line"), "MAT-Generation")
        self._paragraph(endings.get(ending, self._("The maternal line is complete.")))
        self._paragraph(
            self._("Note: This report follows Gramps' recorded main-parent family links. "
                   "It does not establish biological maternity or resolve disputed parentage.")
        )
