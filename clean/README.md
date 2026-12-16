# clean/ — Stage 3 output

One normalized JSON file per valid product, all with the same flat schema:
`product_id`, `name`, `category`, `price`, `color`, `stock` and `created_at`.
Written by `process_jsons.py` on every run; its contents are not versioned.
