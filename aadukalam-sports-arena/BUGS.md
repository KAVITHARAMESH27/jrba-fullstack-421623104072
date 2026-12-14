# Quote feature bug log

| Ticket | Side | Fix | Proof to run |
|---|---|---|---|
| T1 | Server/client contract | Quote endpoint accepts the agreed query names and returns `total`, `subtotal`, `gst`, and line rates. | `test_quote_contract` |
| T2 | Browser | Format the numeric `total` returned by the API, not a missing property. | Browser quote after selecting a slot |
| T3 | Server | Peak pricing starts at 18:00 (`hour >= 18`). | `test_peak_starts_at_six` |
| T4 | Server | A 21:00 start for one hour is valid when it ends at 22:00. | `test_last_slot_is_valid` |
| T5 | Server | GST uses integer half-up rounding. | `test_gst_rounds_half_up` |
| T6 | Browser | Build today's date from local calendar components, avoiding UTC date rollover. | `test_today_iso_local_components` |
