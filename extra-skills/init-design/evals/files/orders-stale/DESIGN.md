# House style for the parts desk

<!-- Reviewed with the desk team. Keep the wording of the second section. -->

## Look

Pages are plain and dense. `static/theme.css` holds the colors. The accent color is `#0055aa`.

## Why refunds have their own page

Desk staff scan barcodes all day, and the scanner sends Enter after each code. A dialog would be confirmed by accident.

## Lists

Copy `templates/orders.html`. Customers without a name show as “n/a”. Amounts have two decimals and the column header names the currency.
