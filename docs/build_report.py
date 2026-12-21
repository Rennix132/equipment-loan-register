import argparse
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

from pypdf import PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


INK = colors.black
SUBTLE = colors.HexColor('#444444')
LINE = colors.HexColor('#CCCCCC')
TINT = colors.HexColor('#F3F3F3')
WIDTH, HEIGHT = A4
MARGIN = 47
SOURCES = {
    '1': ('Barnard College IMATS. Equipment Room Policies.', 'https://imats.barnard.edu/equipment-room'),
    '2': ('Arizona State University, Cronkite School. Equipment Policy.', 'https://knightcenter.asu.edu/about/policies/equipment'),
    '3a': ('Snipe-IT. Inventory Basics.', 'https://snipe-it.readme.io/docs/overview'),
    '3b': ('Snipe-IT. Calendar.', 'https://snipe-it.readme.io/docs/calendar'),
    '3c': ('Snipe-IT. Email Alerts.', 'https://snipe-it.readme.io/docs/email-alerts'),
    '3d': ('Snipe-IT. Installation.', 'https://snipe-it.readme.io/docs/installation'),
    '4a': ('Cheqroom. How To: Create and Manage Check-outs and Check-ins.', 'https://knowledge.cheqroom.com/helpcenter/how-to-create-and-manage-check-outs-and-check-ins'),
    '4b': ('Cheqroom. Mark Your Items as Unavailable.', 'https://knowledge.cheqroom.com/helpcenter/mark-your-items-as-fully-or-partially-unavailable'),
    '5a': ('myTurn. Item Check In / Check Out and Renewal.', 'https://support.myturn.com/hc/en-us/articles/206389387-Item-Check-In-Check-Out-and-Renewal'),
    '5b': ('myTurn. Loan Life Cycle: From (Optional) Reservations to Returns.', 'https://support.myturn.com/hc/en-us/articles/49877827305997-Loan-Life-Cycle-From-Optional-Reservations-to-Returns'),
    '6': ('Richards, M., & Ford, N. (2020). Fundamentals of Software Architecture (1st ed., chs. 2, 4-5, 18). O’Reilly Media.', 'https://www.oreilly.com/library/view/fundamentals-of-software/9781492043447/'),
    '7a': ('Django 5.2 documentation. django.contrib.auth.', 'https://docs.djangoproject.com/en/5.2/ref/contrib/auth/'),
    '7b': ('Django 5.2 documentation. Databases.', 'https://docs.djangoproject.com/en/5.2/ref/databases/#sqlite-notes'),
    '7c': ('Django 5.2 documentation. Constraints Reference.', 'https://docs.djangoproject.com/en/5.2/ref/models/constraints/#uniqueconstraint'),
    '7d': ('SQLite. Partial Indexes.', 'https://www.sqlite.org/partialindex.html'),
    '8': ('Pallets. Flask Tutorial: Define and Access the Database.', 'https://flask.palletsprojects.com/en/stable/tutorial/database/'),
    '9': ('PostgreSQL Documentation. Starting the Database Server.', 'https://www.postgresql.org/docs/current/server-start.html'),
}


def hyperlink(label, url):
    return f'<link href="{escape(url, quote=True)}" color="#000000"><u>{escape(label)}</u></link>'


def source_link(key, label):
    return hyperlink(label, SOURCES[key][1])


def draw_report(path, args):
    pdfmetrics.registerFont(TTFont('Report', str(args.font)))
    pdfmetrics.registerFont(TTFont('ReportBold', str(args.bold_font)))
    pdfmetrics.registerFontFamily('Report', normal='Report', bold='ReportBold')

    styles = {
        'title': ParagraphStyle('title', fontName='ReportBold', fontSize=28, leading=30, textColor=INK, spaceAfter=8),
        'subtitle': ParagraphStyle('subtitle', fontName='Report', fontSize=13.3, leading=17, textColor=SUBTLE, spaceAfter=9),
        'h1': ParagraphStyle('h1', fontName='ReportBold', fontSize=21, leading=25, textColor=INK, spaceAfter=9),
        'h2': ParagraphStyle('h2', fontName='ReportBold', fontSize=13.0, leading=16, textColor=INK, spaceBefore=8, spaceAfter=4, keepWithNext=True),
        'body': ParagraphStyle('body', fontName='Report', fontSize=11.1, leading=14.0, textColor=INK, spaceAfter=6),
        'cell': ParagraphStyle('cell', fontName='Report', fontSize=10.3, leading=12.8, textColor=INK, alignment=TA_LEFT),
        'cell_head': ParagraphStyle('cell_head', fontName='ReportBold', fontSize=10.3, leading=12.8, textColor=colors.white),
        'ref': ParagraphStyle('ref', fontName='Report', fontSize=9.6, leading=11.7, textColor=INK, spaceAfter=2.3),
    }
    story = []

    def p(value, style='body'):
        story.append(Paragraph(value, styles[style]))

    def sub(title):
        p(title, 'h2')

    def section(title):
        story.append(PageBreak())
        p(title, 'h1')

    def table(headers, rows, widths):
        converted = [[Paragraph(value, styles['cell_head']) for value in headers]]
        converted.extend([Paragraph(value, styles['cell']) for value in row] for row in rows)
        block = Table(converted, colWidths=widths, repeatRows=1, hAlign='LEFT')
        block.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), INK),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, TINT]),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, 1), (-1, -1), 0.5, LINE),
        ]))
        story.extend([block, Spacer(1, 6)])

    p('Equipment Loan Register', 'title')
    p('Problem Definition and Related Work', 'subtitle')
    p(f'<b>{escape(args.name)}</b> &nbsp;&nbsp; Student ID {escape(args.student_id)}<br/>Individual graduation project &nbsp;&nbsp; Week 2')

    sub('Project Charter')
    p('This charter records the Week 1 project fundamentals for PA1. This is the first assignment and no instructor feedback has been received. The project topic and comparison set are proposed for instructor and graduation project supervisor approval.')

    sub('Problem and evidence')
    p('At a shared campus equipment desk, staff need to know whether a specific tagged item is available, who has it if it is out, and when it is due. When checkout and return records are incomplete or out of date, staff cannot reliably make that decision or follow up on late loans. The same uncertainty affects the next borrower who needs the item for coursework.')
    p(f'{source_link("1", "Barnard College’s equipment room policy")} requires patrons to return gear by a scheduled end time and explains that late returns limit access for other users. The {source_link("2", "Cronkite Equipment Lab policy at Arizona State University")} sets a maximum loan period and uses assigned return times and consequences for late returns. These policies establish why borrower and deadline records matter in this setting.')
    p('The proposed setting is a single university media or teaching lab. Its actual tools, loan volume and incident rate are unknown. A short walkthrough with the custodian should verify the workflow and whether overdue tracking is a local pain point before implementation.')

    sub('Stakeholders')
    p('<b>Lab assistants</b> record handovers and check outstanding loans. <b>Borrowers</b> are students or instructors who need equipment for coursework. The <b>lab manager</b> owns the lending process and decides which staff can operate the register.')

    sub('Aim and objectives')
    p('<b>Aim.</b> Build and evaluate a small browser-based register that gives desk staff a current record of availability, borrower responsibility and return deadlines for individually tagged equipment.')
    p('<b>1.</b> Link each checkout to one tagged asset, one borrower, a due date and time, and the issuing operator.<br/><b>2.</b> Record returns, preserve loan history, and enforce at most one open loan per asset.<br/><b>3.</b> Provide an overdue view that staff can use to identify the borrower and deadline.<br/><b>4.</b> Test operational accuracy and compare task time and errors against a structured spreadsheet.')

    sub('Planning assumptions')
    p('One student, 150 course hours, one site and time zone, up to 200 assets and up to three concurrent staff sessions. Development and evaluation use synthetic records. These are scope assumptions and should be checked with the local lab.')

    section('Comparison of existing solutions')
    p('The comparison uses official product documentation. The same three criteria apply to all solutions. The fit assessment is based on documented workflows. Usability, measured task times and simultaneous-write behavior are unknown without testing.')
    p('<b>A. Availability.</b> Can staff identify an individual item and tell whether it is available?<br/><b>B. Loan lifecycle.</b> Can staff issue it to a specific person with a deadline and record its return?<br/><b>C. Overdue handling.</b> How does the documented workflow surface late loans?')

    table(['Solution and evidence', 'Findings by criterion', 'Strengths and limitations', 'Relevance'], [
        [f'<b>{source_link("3a", "Snipe-IT")}</b>',
         f'<b>A.</b> {source_link("3a", "Unique tags and assignment status")}.<br/><b>B.</b> User assignment, {source_link("3b", "expected check-in")} and check-in actions.<br/><b>C.</b> The calendar shows expected dates and {source_link("3c", "scheduled email")} can flag approaching or due returns.',
         f'Assignment prevents a second checkout before return. {source_link("3d", "Self-hosting requires PHP and a MySQL or MariaDB database")}. Scheduled email also requires a scheduler when self-hosted.',
         'Use tag-based lookup and the one-open-loan rule. The MVP can surface late loans in the browser with fewer deployment components.'],
        [f'<b>{source_link("4a", "Cheqroom")}</b>',
         f'<b>A.</b> {source_link("4b", "Item status and configurable availability")}.<br/><b>B.</b> Checkout names a user and sets dates. Staff can return selected items or kits.<br/><b>C.</b> Open checkout can have {source_link("4a", "Overdue status")}.',
         'The multi-item flow supports partial returns. Draft checkouts can hold items out of availability, so staff must manage stale drafts or configure cleanup.',
         'Use explicit overdue status. A one-item immediate handover can omit draft checkouts, reservations and partial-return logic.'],
        [f'<b>{source_link("5a", "myTurn")}</b>',
         f'<b>A.</b> Staff look up items by internal ID. Post-return availability can depend on status and reservation settings.<br/><b>B.</b> A {source_link("5a", "member cart")} records issue, due date and return.<br/><b>C.</b> Cart warnings and {source_link("5b", "optional overdue emails")} are documented.',
         'The same cart can issue, renew and return multiple items. Staff confirm a cart transaction even for one item, through a workflow that can also handle memberships and fees.',
         'Keep a staff-mediated workflow and per-loan dates. A dedicated outstanding-loan list fits the proposed desk’s narrower process.'],
    ], [76, 156, 142, 115])

    sub('Implication for the proposed register')
    p('All three products cover the central lending workflow. The project addresses a local fit question: can a single-site desk handle its routine transactions through a small register with one immediate handover form and a direct overdue view? A dedicated form may reduce the steps needed for this setting. The spreadsheet comparison will test that premise. A campus that needs reservations, payments or broader asset management may prefer an existing product.')

    section('Baseline and evaluation')
    sub('Structured spreadsheet baseline')
    p('The reference workbook has Assets, Borrowers and Loans sheets, with one row per loan, dropdowns for asset tags and borrower IDs, and an active-loan filter. An overdue formula flags open rows with due times before the fixed evaluation time. Staff check for an active loan before adding a row and record the return on the original row.')
    p('Both tools use equivalent data, inputs and tasks. Dropdowns and an overdue filter represent a practical manual workflow. The local lab’s actual tools still need to be confirmed.')

    sub('Comparison protocol')
    p('Prepare matched datasets with 200 assets, 60 borrowers, 300 closed loans and 40 open loans, including 12 overdue. Use the same computer, equivalent start screens, equal practice time and a dataset reset before each run. Ask four volunteers familiar with desk work to complete two checkouts, two returns and one overdue lookup per tool. Counterbalance tool order and use equivalent task variants.')
    p('Time each task from prompt to saved record or submitted overdue list. Record completion and errors, including wrong tags, borrowers, deadlines or rows. Report successful-task medians and completion counts. If volunteers are unavailable, label the developer-only run as a pilot.')

    sub('Acceptance targets and checks')
    table(['Metric', 'Target', 'Verification'], [
        ['Core workflow correctness', '12 of 12 scripted cases pass.', 'Check asset lookup, valid checkout, invalid inputs, active-loan conflict, return, repeated return and history. Inspect saved state after failed writes.'],
        ['Concurrent checkout integrity', 'In 20 of 20 runs, exactly one checkout succeeds and exactly one open loan remains.', 'Submit requests for the same available tag from two independent staff sessions. Inspect responses and stored rows after each run.'],
        ['Overdue list accuracy', 'Exact expected asset and borrower set in all 10 fixture states.', 'Test a frozen clock with due-before, due-at and due-after cases. Verify that a returned loan never appears in the active overdue list.'],
        ['Operator access control', 'All six planned authorization checks pass.', 'Check signed-out and signed-in non-operator access for blocked read/write, ordinary operator access, and administrator-only account management.'],
        ['Desk task performance', 'Median successful overdue lookup at least 25% faster than the workbook. Checkout and return medians no slower, with no additional task errors or failures.', 'Use the paired runs above. Report time and success/error counts per tool and task. Compute percentage improvement against the workbook median.'],
    ], [111, 159, 219])

    section('MVP, effort and technology')
    sub('Scope')
    p('<b>In scope.</b> Staff sign-in, administrator-managed operator accounts, searchable tagged equipment, minimal borrower records, one-item checkout and check-in, current loan status, overdue list, and per-asset history. Loans store the issue and return operators and timestamps. The demo uses seeded synthetic records and includes single-host setup and restore instructions.')
    p('<b>Out of scope.</b> Borrower self-service, reservations, renewals, payments, reminders, scanner integration, multi-site inventory, repairs, campus single sign-on and production rollout. Staff continue to check eligibility and physical condition at the desk.')

    sub('150-hour course budget')
    table(['Work package', 'Hours', 'Work package', 'Hours'], [
        ['Charter, evidence and scope review', '18', 'Account setup and migrations', '14'],
        ['Item and borrower records', '18', 'Checkout, return and history', '32'],
        ['Active and overdue views', '14', 'Testing and baseline comparison', '26'],
        ['Setup guide, restore and demo', '16', 'Contingency', '12'],
    ], [193, 54, 188, 54])

    sub('Technology choices and trade-offs')
    p(f'The architecture priorities are record integrity, short desk interactions and low setup effort. The choice of one deployable web application follows the trade-off and architecture-characteristic approach in {source_link("6", "Fundamentals of Software Architecture")}.')
    p(f'<b>Python and Django 5.2, server-rendered HTML/CSS.</b> Django supplies {source_link("7a", "authentication and permissions")}. Forms and templates support keyboard-driven browser workflows without maintaining a separate front-end application. Flask with SQLite is a viable lightweight alternative. Its {source_link("8", "database tutorial")} builds explicit database access, and the project would need to assemble equivalent permissions, forms and migrations through extensions or custom code. The proposal assumes time to learn Django and budgets that work under setup.')
    p(f'<b>SQLite for single-host delivery.</b> A {source_link("7c", "conditional unique constraint")} on the asset in open loans protects against duplicate checkout through a {source_link("7d", "partial unique index")}. Short transactions cover issue and return, with an atomic update conditioned on the loan still being open for check-in. Django documents SQLite’s {source_link("7b", "limited write concurrency")}. PostgreSQL is an alternative if the concurrency check exposes persistent lock contention. It adds a managed database or a {source_link("9", "separate server process")}.')
    p('<b>Data and access.</b> Keep a borrower code and display name only. Restrict loan access to authenticated operators and use framework-provided request protection. Store timestamps in UTC and display them in the lab’s time zone. Derive active and overdue status from the loan record. The overdue rule is an open loan with due time strictly before the current time.')

    section('Project evidence and references')
    sub('Individual contribution and prior-work snapshot')
    p(f'{escape(args.name)} selected the topic and is the sole student responsible for reviewing the evidence, validating the local workflow, implementing and testing the software, maintaining the repository and defending the work. The PA1 draft and planning artifacts were prepared with AI assistance. No earlier prototype, dataset or code was supplied or incorporated. Development and evaluation are planned course work.')

    sub('Repository and task board')
    if args.repository_url and args.board_url:
        p(f'{hyperlink("Project repository", args.repository_url)} and {hyperlink("Project task board", args.board_url)}. See <b>docs/prior-work.md</b> for the starting snapshot and <b>docs/ai-log.md</b> for the AI use log.')
    else:
        location = 'The ZIP is embedded in this PDF.' if args.attach else 'The ZIP is supplied separately.'
        p(f'The project repository and versioned <b>TASK_BOARD.md</b> are supplied in <b>equipment-loan-register.zip</b>. {location} The archive includes Git history, the prior-work snapshot and the AI log. Reviewer-accessible hosted URLs are pending.')

    sub('AI Use Statement')
    p('OpenAI Codex was used to propose topics, locate and check public sources, draft and format the report, prepare the comparison matrix, develop the baseline and evaluation plan, and prepare the board, prior-work record and defence notes. Key prompts are recorded in <b>docs/ai-log.md</b>. The student is responsible for verifying the claims and explaining the work during the defence.')

    sub('References')
    for label, url in SOURCES.values():
        p(hyperlink(label, url), 'ref')

    def draw_furniture(canvas, document):
        canvas.setTitle('PA1 - Equipment Loan Register')
        canvas.setAuthor(args.name)
        canvas.setFont('ReportBold', 9)
        canvas.setFillColor(INK)
        canvas.drawString(MARGIN, HEIGHT - 32, 'PROJECT ASSIGNMENT 1')
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(0.6)
        canvas.line(MARGIN, HEIGHT - 39, WIDTH - MARGIN, HEIGHT - 39)
        canvas.line(MARGIN, 40, WIDTH - MARGIN, 40)
        canvas.setFont('Report', 9)
        canvas.setFillColor(SUBTLE)
        canvas.drawString(MARGIN, 26, 'Equipment Loan Register')
        canvas.drawRightString(WIDTH - MARGIN, 26, str(document.page))

    SimpleDocTemplate(str(path), pagesize=A4, topMargin=54, bottomMargin=49,
                      leftMargin=MARGIN, rightMargin=MARGIN).build(
        story, onFirstPage=draw_furniture, onLaterPages=draw_furniture,
    )


def main():
    parser = argparse.ArgumentParser(description='Build the Equipment Loan Register PA1 report.')
    parser.add_argument('--name', required=True)
    parser.add_argument('--student-id', required=True)
    parser.add_argument('--repository-url')
    parser.add_argument('--board-url')
    parser.add_argument('--attach', type=Path, help='Companion ZIP to embed in the PDF.')
    parser.add_argument('--font', type=Path, default=Path('C:/Windows/Fonts/calibri.ttf'))
    parser.add_argument('--bold-font', type=Path, default=Path('C:/Windows/Fonts/calibrib.ttf'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if bool(args.repository_url) != bool(args.board_url):
        parser.error('Supply both hosted links together.')
    for url in (args.repository_url, args.board_url):
        if url and not url.startswith('https://'):
            parser.error('Hosted links must start with https://.')
    if args.attach:
        with TemporaryDirectory() as directory:
            draft = Path(directory) / 'pa1-report.pdf'
            draw_report(draft, args)
            writer = PdfWriter(clone_from=str(draft))
            writer.add_attachment(args.attach.name, args.attach.read_bytes())
            writer.write(str(args.output))
    else:
        draw_report(args.output, args)


if __name__ == '__main__':
    main()
