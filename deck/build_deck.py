"""
Session-evolving learning deck for Hibernate Validator / Jakarta Bean Validation.

This script is the single source of truth for the deck. To EVOLVE the deck as we learn
more in the session, append entries to the SLIDES list (or edit existing ones) and re-run:

    python deck/build_deck.py

Output: deck/validator-learning-deck.pptx  (a real .pptx — opens in PowerPoint/Keynote/Slides)
"""

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn

# ----------------------------------------------------------------------------- palette
BG        = RGBColor(0x0F, 0x17, 0x2A)  # slate-900
PANEL     = RGBColor(0x1E, 0x29, 0x3B)  # slate-800
SPRING    = RGBColor(0x6D, 0xB3, 0x3F)  # Spring green (primary accent)
SKY       = RGBColor(0x38, 0xBD, 0xF8)  # sky-400  (secondary accent)
AMBER     = RGBColor(0xFB, 0xBF, 0x24)  # amber-400 (warnings / traps)
TEXT      = RGBColor(0xE2, 0xE8, 0xF0)  # slate-200
MUTED     = RGBColor(0x94, 0xA3, 0xB8)  # slate-400
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
HDR_TXT   = RGBColor(0x0F, 0x17, 0x2A)
FONT      = "Segoe UI"
MONO      = "Consolas"

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

# ----------------------------------------------------------------------------- helpers
def _fill(shape, color):
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()

def _bg(slide, color=BG):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color

def _rect(slide, l, t, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    sp = slide.shapes.add_shape(shape, l, t, w, h)
    _fill(sp, color)
    sp.shadow.inherit = False
    return sp

def _text(slide, l, t, w, h, runs, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    """runs: list of paragraphs; each paragraph is a list of run-dicts or a single dict."""
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for i, para in enumerate(runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = para.get("align", align) if isinstance(para, dict) else align
        if isinstance(para, dict):
            p.space_after = Pt(para.get("space_after", 6))
            p.space_before = Pt(para.get("space_before", 0))
            if "level" in para:
                p.level = para["level"]
            chunks = para["runs"]
        else:
            chunks = para
        for c in chunks:
            r = p.add_run()
            r.text = c["text"]
            r.font.size = Pt(c.get("size", 18))
            r.font.bold = c.get("bold", False)
            r.font.italic = c.get("italic", False)
            r.font.name = c.get("font", FONT)
            r.font.color.rgb = c.get("color", TEXT)
    return box

def _bullet(text, color=TEXT, size=18, bold=False, level=0, prefix="▸ ", space_after=10, font=FONT):
    return {"runs": [{"text": prefix, "color": SPRING, "size": size, "bold": True},
                     {"text": text, "color": color, "size": size, "bold": bold, "font": font}],
            "level": level, "space_after": space_after}

def _header(slide, kicker, title):
    _rect(slide, 0, 0, Inches(0.18), SLIDE_H, SPRING)            # left accent rail
    _text(slide, Inches(0.6), Inches(0.45), Inches(12.2), Inches(0.4),
          [[{"text": kicker.upper(), "color": SKY, "size": 13, "bold": True}]])
    _text(slide, Inches(0.6), Inches(0.8), Inches(12.2), Inches(0.9),
          [[{"text": title, "color": WHITE, "size": 30, "bold": True}]])
    _rect(slide, Inches(0.6), Inches(1.62), Inches(2.2), Pt(3), SPRING)

# ----------------------------------------------------------------------------- renderers
def render_title(slide, s):
    _bg(slide)
    _rect(slide, 0, Inches(2.55), SLIDE_W, Inches(0.06), SPRING)
    _text(slide, Inches(0.9), Inches(2.7), Inches(11.5), Inches(1.6),
          [[{"text": s["title"], "color": WHITE, "size": 46, "bold": True}]])
    _text(slide, Inches(0.92), Inches(4.25), Inches(11.5), Inches(0.7),
          [[{"text": s["subtitle"], "color": SKY, "size": 22, "bold": False}]])
    _text(slide, Inches(0.92), Inches(6.4), Inches(11.5), Inches(0.6),
          [[{"text": s.get("footer", ""), "color": MUTED, "size": 14}]])

def render_bullets(slide, s):
    _bg(slide)
    _header(slide, s.get("kicker", ""), s["title"])
    paras = []
    for b in s["bullets"]:
        if isinstance(b, tuple):
            txt, lvl = b
        else:
            txt, lvl = b, 0
        paras.append(_bullet(txt, level=lvl,
                             color=TEXT if lvl == 0 else MUTED,
                             size=19 if lvl == 0 else 16,
                             bold=lvl == 0,
                             prefix="▸ " if lvl == 0 else "– "))
    _text(slide, Inches(0.7), Inches(2.0), Inches(12.0), Inches(5.0), paras)
    if s.get("note"):
        _rect(slide, Inches(0.7), Inches(6.55), Inches(11.9), Inches(0.62), PANEL)
        _text(slide, Inches(0.95), Inches(6.62), Inches(11.5), Inches(0.5),
              [[{"text": "★ ", "color": AMBER, "size": 15, "bold": True},
                {"text": s["note"], "color": TEXT, "size": 14, "italic": True}]],
              anchor=MSO_ANCHOR.MIDDLE)

def render_table(slide, s):
    _bg(slide)
    _header(slide, s.get("kicker", ""), s["title"])
    headers, rows = s["headers"], s["rows"]
    nrows, ncols = len(rows) + 1, len(headers)
    top = Inches(2.1)
    gtbl = slide.shapes.add_table(nrows, ncols, Inches(0.6), top,
                                  Inches(12.1), Inches(0.5 * nrows)).table
    # column widths
    widths = s.get("widths", [Inches(12.1 / ncols)] * ncols)
    for i, w in enumerate(widths):
        gtbl.columns[i].width = w
    # disable banding style; we color manually
    for c in range(ncols):
        cell = gtbl.cell(0, c)
        cell.fill.solid(); cell.fill.fore_color.rgb = SPRING
        _set_cell(cell, headers[c], HDR_TXT, bold=True, size=15)
    for r in range(1, nrows):
        for c in range(ncols):
            cell = gtbl.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = PANEL if r % 2 else RGBColor(0x16, 0x20, 0x33)
            val = rows[r - 1][c]
            mono = c == ncols - 1 and s.get("mono_last", False)
            _set_cell(cell, val, SKY if mono else TEXT, bold=False, size=14,
                      font=MONO if mono else FONT)
    if s.get("note"):
        _text(slide, Inches(0.7), Inches(6.7), Inches(11.9), Inches(0.5),
              [[{"text": "★ ", "color": AMBER, "size": 14, "bold": True},
                {"text": s["note"], "color": MUTED, "size": 13, "italic": True}]])

def _set_cell(cell, text, color, bold=False, size=14, font=FONT):
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.12); cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.04); cell.margin_bottom = Inches(0.04)
    tf = cell.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = text
    r.font.size = Pt(size); r.font.bold = bold
    r.font.color.rgb = color; r.font.name = font

def render_code(slide, s):
    _bg(slide)
    _header(slide, s.get("kicker", ""), s["title"])
    if s.get("intro"):
        _text(slide, Inches(0.7), Inches(1.95), Inches(12), Inches(0.6),
              [[{"text": s["intro"], "color": MUTED, "size": 16}]])
    top = Inches(2.6) if s.get("intro") else Inches(2.1)
    _rect(slide, Inches(0.6), top, Inches(12.1), Inches(4.0), RGBColor(0x0B, 0x11, 0x20))
    lines = [[{"text": ln or " ", "color": c, "size": 15, "font": MONO}]
             for ln, c in s["code"]]
    _text(slide, Inches(0.95), top + Inches(0.2), Inches(11.6), Inches(3.7), lines)
    if s.get("note"):
        _text(slide, Inches(0.7), Inches(6.8), Inches(11.9), Inches(0.5),
              [[{"text": "★ ", "color": AMBER, "size": 14, "bold": True},
                {"text": s["note"], "color": TEXT, "size": 13, "italic": True}]])

RENDERERS = {"title": render_title, "bullets": render_bullets,
             "table": render_table, "code": render_code}

# ============================================================================= CONTENT
# Append new dicts here to grow the deck through the session.
GREEN = SPRING
SLIDES = [
    {"type": "title",
     "title": "Hibernate Validator, By Doing",
     "subtitle": "A live, session-evolving deck — Jakarta Bean Validation in Spring Boot 4.1",
     "footer": "validationjsr · Spring Boot 4.1.0 · Java 25 · built & updated during the session"},

    {"type": "bullets", "kicker": "The project", "title": "What we're learning on",
     "bullets": [
        "Greenfield Spring Boot app whose sole purpose is to master Bean Validation",
        ("spring-boot-starter-validation transitively pulls in Hibernate Validator (the reference impl)", 1),
        ("Spring Boot 4.1.0 → new starter names: webmvc / webmvc-test / validation-test", 1),
        "Java 25, Maven wrapper, Lombok wired as an annotation processor",
        "We added a DTO, a @Validated service, a controller, and a global exception handler",
     ],
     "note": "Don't add hibernate-validator directly — let Boot manage its version via the starter."},

    {"type": "bullets", "kicker": "Question #1", "title": "When — and which instance — proxies JSR-303 methods?",
     "bullets": [
        "Only ONE of the three validation mechanisms actually uses a proxy",
        "Regular @Validated bean → AOP proxy (the classic 'method validation')",
        ("Proxy BUILT at startup by MethodValidationPostProcessor (a BeanPostProcessor)", 1),
        ("Proxy RUNS at call time via MethodValidationInterceptor → ExecutableValidator", 1),
        "Spring MVC controller params (Boot 3.2+/Spring 6.1+) → built-in, NO proxy",
        "@Valid @RequestBody → inline in the argument resolver, NEVER a proxy",
     ],
     "note": "Proxy is keyed off class-level @Validated — not the parameter constraints themselves."},

    {"type": "table", "kicker": "The big picture", "title": "Three mechanisms, three exceptions",
     "headers": ["Trigger", "Proxy?", "Where it runs", "Exception thrown"],
     "widths": [Inches(3.5), Inches(1.5), Inches(3.6), Inches(3.5)],
     "mono_last": True,
     "rows": [
        ["@Valid @RequestBody", "No", "Argument resolver", "MethodArgumentNotValidException"],
        ["@RequestParam @Min etc.", "No", "HandlerMethodValidator", "HandlerMethodValidationException"],
        ["@Validated service method", "YES", "MethodValidationInterceptor", "ConstraintViolationException"],
     ],
     "note": "The exception type is a reliable fingerprint of which mechanism fired."},

    {"type": "table", "kicker": "Live demo", "title": "We ran it — here's what fired",
     "headers": ["Endpoint (bad input)", "HTTP", "Exception observed"],
     "widths": [Inches(5.4), Inches(1.5), Inches(5.2)],
     "mono_last": True,
     "rows": [
        ["POST /users  {bad body}", "400", "MethodArgumentNotValidException"],
        ["GET /users?page=0", "400", "HandlerMethodValidationException"],
        ["GET /users/promote?age=5", "400", "ConstraintViolationException"],
        ["GET /users/promote-self?age=5", "200", "(none — proxy bypassed!)"],
     ],
     "note": "Ran on port 18080; each path returned its own exception type in the JSON body."},

    {"type": "code", "kicker": "The gotcha", "title": "The self-invocation trap",
     "intro": "Calling a @Validated method via this.* skips the proxy — validation silently doesn't run.",
     "code": [
        ("@Service @Validated", SPRING),
        ("public class UserService {", TEXT),
        ("", TEXT),
        ("    public String promote(@Min(18) int age) { ... }   // validated via proxy", TEXT),
        ("", TEXT),
        ("    public String promoteViaSelfInvocation(int age) {", TEXT),
        ("        return this.promote(age);   // ← proxy BYPASSED, age=5 succeeds", AMBER),
        ("    }", TEXT),
        ("}", TEXT),
     ],
     "note": "Mechanisms #2 and #3 (web-layer) don't have this problem — they aren't proxy-based."},

    {"type": "code", "kicker": "Validation groups", "title": "One DTO, different rules per operation",
     "intro": "A group is an empty marker interface. @Validated(group) selects WHICH constraints run.",
     "code": [
        ("public interface OnCreate {}    // a type token, nothing more", MUTED),
        ("", TEXT),
        ("public record UserDto(", TEXT),
        ("    @Null(groups = OnCreate.class)      // must be null on create", SPRING),
        ("    @NotNull(groups = OnUpdate.class)   // required on update", SKY),
        ("    Long id,", TEXT),
        ("    @NotBlank String name, ...          // no group → Default group", TEXT),
        (") {}", TEXT),
        ("", TEXT),
        ("create(@Validated(OnCreate.class) @RequestBody UserDto dto)        // FOOTGUN", AMBER),
        ("create(@Validated({Default.class, OnCreate.class}) ... dto)        // FIX", SPRING),
     ],
     "note": "Selecting a group is EXCLUSIVE — naming OnCreate replaces Default, it doesn't add to it."},

    {"type": "table", "kicker": "Groups · live proof", "title": "Same bad body, the footgun fires",
     "headers": ["Endpoint", "Group(s) selected", "Errors returned"],
     "widths": [Inches(4.3), Inches(4.0), Inches(3.8)],
     "rows": [
        ["POST /users/create", "OnCreate only", "1 — just 'id' (!!)"],
        ["POST /users/create-fixed", "Default + OnCreate", "4 — id, name, email, age"],
        ["PUT /users/update (no id)", "Default + OnUpdate", "'id is required when updating'"],
     ],
     "note": "Body sent: {id:5, name:'a', email:'nope', age:10}. Groups still throw MethodArgumentNotValidException."},

    {"type": "code", "kicker": "Custom constraint", "title": "Roll your own: @StrongPassword",
     "intro": "Two parts: the annotation (declaration) + a ConstraintValidator (behavior).",
     "code": [
        ("@Constraint(validatedBy = StrongPasswordValidator.class)", SPRING),
        ("public @interface StrongPassword {", TEXT),
        ("    String message() default \"...\";     // these three are", MUTED),
        ("    Class<?>[] groups() default {};       // REQUIRED by the spec", MUTED),
        ("    Class<? extends Payload>[] payload() default {};", MUTED),
        ("    int minLength() default 12;           // your own knobs", SKY),
        ("}", TEXT),
        ("", TEXT),
        ("class StrongPasswordValidator implements ConstraintValidator<StrongPassword,String> {", TEXT),
        ("    public boolean isValid(String v, ConstraintValidatorContext ctx) {", TEXT),
        ("        if (v == null) return true;        // let @NotBlank own nullness", AMBER),
        ("        ctx.disableDefaultConstraintViolation();   // emit one msg per failed rule", SPRING),
        ("    } }", TEXT),
     ],
     "note": "'weak' → 4 messages; missing → @NotBlank fires, not the validator. Still PATH 3."},

    {"type": "code", "kicker": "Cascading", "title": "Validation does NOT recurse by default",
     "intro": "@Valid is opt-in PER reference. No @Valid → the nested object is a black box.",
     "code": [
        ("public record OrderDto(", TEXT),
        ("    @NotNull @Valid       AddressDto shippingAddress,   // cascades in", SPRING),
        ("    @NotNull              AddressDto billingAddress,    // NO @Valid → skipped", AMBER),
        ("    @NotEmpty List<@Valid OrderLineDto> lines           // cascade per element", SKY),
        (") {}", TEXT),
        ("", TEXT),
        ("// @Valid sits on the element TYPE (a TYPE_USE annotation, legal since BV 2.0)", MUTED),
        ("// violation paths: shippingAddress.zipCode , lines[0].quantity", MUTED),
     ],
     "note": "Container constraint (@NotEmpty) and element cascade (@Valid) are independent on one field."},

    {"type": "table", "kicker": "Cascading · live proof", "title": "Same bad data, only @Valid is checked",
     "headers": ["Field (all bad data)", "Has @Valid?", "Errors produced"],
     "widths": [Inches(4.6), Inches(3.2), Inches(4.3)],
     "rows": [
        ["shippingAddress", "yes", "3 — street, city, zipCode"],
        ["billingAddress", "NO", "0 — silently skipped (!!)"],
        ["lines[0]  (List<@Valid ..>)", "element-level", "2 — product, quantity"],
        ["lines (empty)", "@NotEmpty", "'at least one line is required'"],
     ],
     "note": "Cascade is opt-in per reference — forgetting @Valid on billingAddress ships bad data silently."},

    {"type": "bullets", "kicker": "Takeaways", "title": "What to remember",
     "bullets": [
        "@Valid = Jakarta spec annotation; enables cascading into nested objects",
        "@Validated = Spring's variant; adds validation groups (e.g. OnCreate vs OnUpdate)",
        "Property-path shape reveals the validator: 'promote.age' (executable) vs 'age' (object)",
        "ConstraintViolationException is NOT auto-mapped to 400 — add a @RestControllerAdvice",
        ("Without the advice, a service-layer violation becomes a 500", 1),
        "Violations are an unordered set — never depend on which one comes first",
        "Groups select WHICH constraints run; naming a group drops Default unless you re-add it",
        "Custom constraint = @Constraint annotation + ConstraintValidator; null → return true to compose",
        "Cascade is opt-in: @Valid per nested reference; List<@Valid X> for collection elements",
     ],
     "note": "Covered: 3 mechanisms · proxy timing · groups · custom constraints · cascading. A solid working base."},
]

# ============================================================================= build
def build(path):
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    blank = prs.slide_layouts[6]
    for s in SLIDES:
        slide = prs.slides.add_slide(blank)
        RENDERERS[s["type"]](slide, s)
    prs.save(path)
    print(f"Wrote {path} with {len(SLIDES)} slides.")

if __name__ == "__main__":
    import os
    out = os.path.join(os.path.dirname(__file__), "validator-learning-deck.pptx")
    build(out)
