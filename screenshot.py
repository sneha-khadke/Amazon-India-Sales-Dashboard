from pathlib import Path
from playwright.sync_api import sync_playwright


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

SCREENSHOT_DIR = BASE_DIR / "screenshots"
SCREENSHOT_DIR.mkdir(exist_ok=True)

PNG_PATH = SCREENSHOT_DIR / "dashboard.png"
PDF_PATH = SCREENSHOT_DIR / "dashboard.pdf"

DASHBOARD_URL = "http://localhost:8501"


# --------------------------------------------------
# 2. MAIN SCREENSHOT FUNCTION
# --------------------------------------------------

def capture_dashboard():

    with sync_playwright() as p:

        browser = p.chromium.launch(headless=True)

        page = browser.new_page(
            viewport={
                "width": 1440,
                "height": 1000
            },
            device_scale_factor=1
        )

        try:

            # --------------------------------------
            # OPEN DASHBOARD
            # --------------------------------------

            print("Opening Amazon India Dashboard...")

            page.goto(
                DASHBOARD_URL,
                wait_until="domcontentloaded",
                timeout=60000
            )

            page.wait_for_timeout(10000)

            # --------------------------------------
            # 3. LOAD ALL DASHBOARD SECTIONS
            # --------------------------------------

            print("Loading all dashboard sections...")

            page.evaluate("""
                async () => {

                    let previousHeight = 0;

                    for (let i = 0; i < 30; i++) {

                        const currentHeight =
                            document.documentElement.scrollHeight;

                        window.scrollTo(0, currentHeight);

                        await new Promise(resolve =>
                            setTimeout(resolve, 400)
                        );

                        const newHeight =
                            document.documentElement.scrollHeight;

                        if (
                            newHeight === previousHeight &&
                            i > 3
                        ) {
                            break;
                        }

                        previousHeight = newHeight;
                    }

                    window.scrollTo(0, 0);
                }
            """)

            page.wait_for_timeout(3000)

            # --------------------------------------
            # WAIT FOR PLOTLY CHARTS
            # --------------------------------------

            print("Waiting for dashboard charts...")

            try:

                 page.locator(
           '[data-testid="stPlotlyChart"] .js-plotly-plot'
                  ).first.wait_for(
                      state="visible",
                      timeout=60000
                  )

                 page.wait_for_timeout(8000)

                 print("Charts detected successfully!")

            except Exception as e:

                 print("Warning: Chart loading took longer than expected.")
                 print(e)



            

            # --------------------------------------
            # 4. SAVE ORIGINAL FULL-PAGE PNG
            # --------------------------------------

            print("Saving full dashboard PNG...")

            page.screenshot(
                path=str(PNG_PATH),
                full_page=True,
                animations="disabled"
            )

            print("PNG saved successfully!")

            # --------------------------------------
            # 5. PDF-ONLY STYLING
            # --------------------------------------

            print("Preparing  PDF layout...")

            page.add_style_tag(content="""

                /* --------------------------------
                   PAGE SETTINGS
                -------------------------------- */

                @page {
                    size: A4 landscape;
                    margin: 5mm;
                }

                * {
                    box-sizing: border-box !important;

                    -webkit-print-color-adjust: exact !important;

                    print-color-adjust: exact !important;
                }


                /* --------------------------------
                   HIDE SIDEBAR IN PDF ONLY
                -------------------------------- */

                @media print {

                    section[data-testid="stSidebar"],
                    [data-testid="stSidebarCollapsedControl"] {
                        display: none !important;
                    }

                    [data-testid="stHeader"] {
                        display: none !important;
                    }

                    [data-testid="stToolbar"] {
                        display: none !important;
                    }

                }


                /* --------------------------------
                   REMOVE UNNECESSARY HEIGHTS
                -------------------------------- */

                html,
                body,
                #root,
                .stApp,
                [data-testid="stAppViewContainer"],
                [data-testid="stMain"] {

                    height: auto !important;

                    min-height: 0 !important;

                    overflow: visible !important;
                }


                /* --------------------------------
                   EXPAND MAIN CONTENT WIDTH
                -------------------------------- */

                [data-testid="stMainBlockContainer"] {

                    max-width: 100% !important;

                    width: 100% !important;

                    padding: 5px !important;

            
                }


                /* --------------------------------
                   REDUCE VERTICAL GAPS
                -------------------------------- */

                [data-testid="stVerticalBlock"] {

                    gap: 0.35rem !important;

                    min-height: 0 !important;

                }

                [data-testid="stElementContainer"] {

                    margin-bottom: 0 !important;

                    min-height: 0 !important;

                }

                [data-testid="stHorizontalBlock"] {

                    gap: 0.5rem !important;

                    align-items: flex-start !important;
                }


                /* --------------------------------
                   COMPACT HEADINGS
                -------------------------------- */

                h1 {

                    font-size: 25px !important;

                    margin-top: 3px !important;

                    margin-bottom: 5px !important;
                    break-after: avoid !important;
                    page-break-after: avoid !important;
                }

                h2 {

                    font-size: 20px !important;

                    margin-top: 4px !important;

                    margin-bottom: 3px !important;
                    break-after: avoid !important;
                    page-break-after: avoid !important;
                }

                h3 {

                    font-size: 16px !important;

                    margin-top: 3px !important;

                    margin-bottom: 3px !important;
                    break-after: avoid !important;
                    page-break-after: avoid !important;
                }


                /* --------------------------------
                   COMPACT KPI CARDS
                -------------------------------- */

                [data-testid="stMetric"] {

                    padding: 8px !important;

                    break-inside: avoid !important;

                    page-break-inside: avoid !important;

                }


                /* --------------------------------
                   COMPACT SUCCESS MESSAGES
                -------------------------------- */

                [data-testid="stAlert"] {

                    padding: 5px 8px !important;

                    margin: 2px 0 !important;
                }


                /* --------------------------------
                   REDUCE DIVIDER SPACING
                -------------------------------- */

                hr {

                    margin: 3px 0 !important;
                }


                /* --------------------------------
                   DATAFRAME SETTINGS
                -------------------------------- */

                [data-testid="stDataFrame"],
                [data-testid="stTable"] {

                    max-width: 100% !important;

                }


                /* --------------------------------
                   PLOTLY CHART SETTINGS
                -------------------------------- */

                [data-testid="stPlotlyChart"] {
                    width: 100% !important;
                    max-width: 100% !important;
                    margin-top: 1px !important;
                    margin-bottom: 3px !important;

                    break-inside: avoid !important;

                    page-break-inside: auto !important;

                }

                /* Reduce monthly chart height in PDF */

                [data-testid="stPlotlyChart"] .js-plotly-plot,
                [data-testid="stPlotlyChart"] .plot-container,
                [data-testid="stPlotlyChart"] .svg-container {

                    
                    max-width: 100% !important;
                    overflow: visible !important;

                }


                /* --------------------------------
                   KEEP HEADINGS WITH CONTENT
                -------------------------------- */

                h1,
                h2,
                h3 {

                    break-after: avoid !important;

                    page-break-after: avoid !important;
                }

            """)


            # --------------------------------------
            # APPLY PDF-SPECIFIC CHART DIMENSIONS
            # --------------------------------------

            print("Adjusting Plotly chart dimensions...")

            page.emulate_media(media="print")

            page.wait_for_timeout(2000)

            page.evaluate("""
                async () => {

                    const charts = document.querySelectorAll(
                        '[data-testid="stPlotlyChart"] .js-plotly-plot'
                    );

                    for (const chart of charts) {

                        if (
                            !chart._fullLayout ||
                            !window.Plotly
                        ) {
                            continue;
                        }

                        const horizontalBlock =
                            chart.closest(
                                '[data-testid="stHorizontalBlock"]'
                            );

                        const chartsInRow = horizontalBlock
                            ? horizontalBlock.querySelectorAll(
                                '[data-testid="stPlotlyChart"]'
                              ).length
                            : 1;

                        // Balanced chart heights

                        const chartHeight =
                            chartsInRow > 1 ? 260 : 300;

                        await Plotly.relayout(
                            chart,
                            {
                                height: chartHeight,
                                autosize: true,
                                margin: {
                                     t: 35;
                                     b: 55;
                                     l: 60;
                                     r: 45
                                     }
                            }
                        );

                        // Recalculate chart dimensions

                        await Plotly.Plots.resize(chart);

                    }

                }
            """)

            page.wait_for_timeout(3000)

            # --------------------------------------
            # 6. EXPORT PDF
            # --------------------------------------

            print("Generating compact PDF...")

            page.pdf(
                path=str(PDF_PATH),
                format="A4",
                landscape=True,
                scale=0.75,
                print_background=True,
                prefer_css_page_size=True,
                margin={
                    "top": "5mm",
                    "bottom": "5mm",
                    "left": "5mm",
                    "right": "5mm"
                }
            )
            print("PDF saved successfully!")

            # --------------------------------------
            # 7. EXPORT COMPLETED
            # --------------------------------------

            print("\n================================")
            print("ALL EXPORTS COMPLETED")
            print("================================")

            print(f"PNG: {PNG_PATH}")

            print(f"PDF: {PDF_PATH}")

        finally:

            browser.close()


# --------------------------------------------------
# 8. RUN SCRIPT
# --------------------------------------------------

if __name__ == "__main__":

    capture_dashboard()