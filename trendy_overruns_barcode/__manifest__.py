{
    "name": "Trendy Overruns Barcode Variant Codes",
    "version": "19.0.1.1.0",
    "summary": "Let the Barcode app read Disloq variant codes such as 2608060227122-14",
    "author": "Trendy Overruns Boutique",
    "category": "Inventory/Inventory",
    "license": "LGPL-3",
    "depends": ["stock_barcode", "point_of_sale", "trendy_overruns_import"],
    "data": [
        "security/groups.xml",
        "security/ir.model.access.csv",
        "views/branch_product_menus.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "trendy_overruns_barcode/static/src/barcode_variant_code.js",
        ],
    },
    "auto_install": True,
    "installable": True,
}
