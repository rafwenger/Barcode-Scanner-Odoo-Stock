import reflex as rx
from app.states.scanner_state import ScannerState


def location_row(location: rx.Var[dict]) -> rx.Component:
    return rx.el.div(
        rx.el.p(location["name"], class_name="text-base font-semibold text-gray-900"),
        rx.el.p(
            location["quantity"].to_string() + " units",
            class_name="text-base font-medium text-gray-700",
        ),
        class_name="flex justify-between items-center py-2 px-4 rounded-md even:bg-gray-100",
    )


def product_card(product: rx.Var[dict]) -> rx.Component:
    """Displays the product information in a styled card."""
    return rx.el.div(
        rx.el.h3(
            "Stock Information",
            class_name="text-lg font-semibold text-gray-800 border-b pb-3 mb-4 font-['Lora']",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.p("Product Name", class_name="text-sm font-medium text-gray-500"),
                rx.el.p(
                    product["name"], class_name="text-base font-semibold text-gray-900"
                ),
                class_name="flex-1",
            ),
            rx.el.div(
                rx.el.p("SKU", class_name="text-sm font-medium text-gray-500"),
                rx.el.p(
                    product["sku"], class_name="text-base font-semibold text-gray-900"
                ),
                class_name="flex-1",
            ),
            class_name="flex justify-between gap-4 mb-4",
        ),
        rx.el.div(
            rx.el.div(
                rx.el.p(
                    "Total Quantity", class_name="text-sm font-medium text-gray-500"
                ),
                rx.el.p(
                    product["quantity"],
                    class_name="text-3xl font-bold text-sky-600 font-['Lora']",
                ),
                class_name="flex-1",
            ),
            class_name="flex justify-between items-center bg-gray-50 p-4 rounded-lg mb-4",
        ),
        rx.el.div(
            rx.el.h4(
                "Stock by Location",
                class_name="text-md font-semibold text-gray-700 mb-2",
            ),
            rx.el.div(
                rx.foreach(product["locations"], location_row), class_name="space-y-1"
            ),
        ),
        class_name="w-full p-6 bg-white rounded-lg shadow-[0px_1px_3px_rgba(0,0,0,0.12)] border border-gray-200",
    )


def loading_skeleton() -> rx.Component:
    """A skeleton loader to show while fetching data."""
    return rx.el.div(
        rx.el.div(class_name="h-6 bg-gray-200 rounded w-1/3 mb-6"),
        rx.el.div(
            rx.el.div(
                rx.el.div(class_name="h-4 bg-gray-200 rounded w-1/4 mb-2"),
                rx.el.div(class_name="h-5 bg-gray-200 rounded w-1/2"),
                class_name="flex-1",
            ),
            rx.el.div(
                rx.el.div(class_name="h-4 bg-gray-200 rounded w-1/4 mb-2"),
                rx.el.div(class_name="h-5 bg-gray-200 rounded w-1/3"),
                class_name="flex-1",
            ),
            class_name="flex justify-between gap-4 mb-4",
        ),
        rx.el.div(rx.el.div(class_name="h-16 bg-gray-200 rounded-lg")),
        class_name="w-full p-6 bg-white rounded-lg shadow-[0px_1px_3px_rgba(0,0,0,0.12)] border border-gray-200 animate-pulse",
    )


def error_display() -> rx.Component:
    """Displays an error message."""
    return rx.el.div(
        rx.el.div(
            rx.icon("flag_triangle_right", class_name="h-6 w-6 text-red-500 mr-3"),
            rx.el.p(ScannerState.error_message, class_name="text-red-700 font-medium"),
            class_name="flex items-center",
        ),
        class_name="w-full p-4 bg-red-100 border border-red-200 rounded-lg",
    )


def index() -> rx.Component:
    """The main page of the barcode scanner app."""
    return rx.el.main(
        rx.el.div(
            rx.el.div(
                rx.icon("barcode", class_name="h-10 w-10 text-sky-600 mb-4"),
                rx.el.h1(
                    "Odoo Stock Scanner",
                    class_name="text-3xl font-bold text-gray-800 font-['Lora']",
                ),
                rx.el.p(
                    "Enter a barcode to check stock levels.",
                    class_name="text-gray-600 mt-2",
                ),
                class_name="text-center mb-8",
            ),
            rx.el.div(
                rx.el.div(
                    rx.el.input(
                        placeholder="Scan or enter barcode...",
                        on_change=ScannerState.set_barcode,
                        type="text",
                        class_name="w-full h-[48px] px-4 text-base bg-white border rounded-lg transition-colors duration-300 focus:outline-none focus:ring-2 focus:ring-sky-500",
                        default_value=ScannerState.barcode,
                    ),
                    rx.el.button(
                        rx.icon("search", class_name="h-5 w-5"),
                        "Search",
                        on_click=ScannerState.search_product,
                        disabled=~ScannerState.is_valid_barcode
                        | ScannerState.is_loading,
                        class_name="flex items-center gap-2 h-[48px] px-6 text-white font-semibold bg-sky-600 rounded-lg shadow-md hover:bg-sky-700 hover:shadow-lg focus:outline-none focus:ring-2 focus:ring-sky-500 focus:ring-offset-2 transition-all duration-300 disabled:bg-gray-400 disabled:shadow-none disabled:cursor-not-allowed group",
                    ),
                    class_name="flex items-start gap-4",
                ),
                rx.cond(
                    ~ScannerState.is_valid_barcode,
                    rx.el.p(
                        ScannerState.error_message,
                        class_name="text-sm text-red-600 mt-1 pl-1",
                    ),
                    None,
                ),
                class_name="mb-8 w-full",
            ),
            rx.el.div(
                rx.cond(
                    ScannerState.is_loading,
                    loading_skeleton(),
                    rx.cond(
                        ScannerState.scanned_product,
                        product_card(ScannerState.scanned_product),
                        rx.cond(
                            ScannerState.error_message != "",
                            error_display(),
                            rx.el.div(
                                rx.icon(
                                    "info", class_name="h-5 w-5 text-gray-400 mr-2"
                                ),
                                rx.el.p(
                                    "Results will be displayed here.",
                                    class_name="text-gray-500",
                                ),
                                class_name="flex items-center justify-center p-8 border-2 border-dashed border-gray-300 rounded-lg",
                            ),
                        ),
                    ),
                ),
                class_name="w-full",
            ),
            class_name="flex flex-col items-center w-full max-w-2xl mx-auto p-4 sm:p-8",
        ),
        class_name="font-['Inter'] bg-gray-50 min-h-screen flex items-center justify-center",
    )


app = rx.App(
    theme=rx.theme(appearance="light"),
    head_components=[
        rx.el.link(rel="preconnect", href="https://fonts.googleapis.com"),
        rx.el.link(rel="preconnect", href="https://fonts.gstatic.com", cross_origin=""),
        rx.el.link(
            href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Lora:wght@400;700&display=swap",
            rel="stylesheet",
        ),
    ],
)
app.add_page(index)