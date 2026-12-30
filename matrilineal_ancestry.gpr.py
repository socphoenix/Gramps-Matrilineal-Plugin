# Gramps plugin registration for Matrilineal Ancestry Report
from gramps.gen.plug._pluginreg import *
from gramps.gen.const import GRAMPS_LOCALE as glocale

_ = glocale.translation.gettext

register(
    REPORT,
    id="MatrilinealAncestry",
    name=_("Matrilineal Ancestry"),
    description=_("Produces a text report following a person's direct maternal line."),
    version="1.0.1",
    gramps_target_version="6.0",
    status=STABLE,
    fname="matrilineal_ancestry.py",
    authors=["OpenAI"],
    authors_email=[""],
    category=CATEGORY_TEXT,
    require_active=True,
    reportclass="MatrilinealAncestryReport",
    optionclass="MatrilinealAncestryOptions",
    report_modes=[REPORT_MODE_GUI, REPORT_MODE_CLI],
)
