{
    "name": "Trendy Overruns POS",
    "version": "19.0.1.0.0",
    "summary": "Peso discounts, cashback points and branch receipts for the Overruns registers",
    "author": "Trendy Overruns Boutique",
    "category": "Sales/Point of Sale",
    "license": "LGPL-3",
    "depends": ["point_of_sale", "pos_hr", "pos_loyalty"],
    "data": [
        "views/pos_config_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "trendy_overruns_pos/static/src/pos/**/*",
        ],
    },
    "post_init_hook": "post_init_hook",
    "installable": True,
}
