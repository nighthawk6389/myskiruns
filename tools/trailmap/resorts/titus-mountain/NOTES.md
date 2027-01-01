# Titus Mountain (New York): begun, not in the app yet

Nothing of it is registered or live. Found on 2027-01-01:

- **Map:** "Download Map" on https://www.titusmountain.com/trail-map (plain curl), a PDF made in 2019, still the resort's newest:
  `https://www.titusmountain.com/_files/ugd/b125f1_0139d55a9b7d49f889b045c2e53c20c0.pdf`, 162,417,780 bytes, SHA-256
  `7807e185d1ea3ee346d9a10d06435b4a590c7080573569b1b3bd56de2c12f7f6`. One flat picture, 8979 x 4373 px, no text or vectors.
  It draws no lines: white slopes between trees, names and symbols beside them. Green hatching is "forever wild" (ungroomed), brown is a glade.
- **Method:** Waterville Valley's and Mount Sunapee's: points read down the middle of each slope (`names.py`), `slope_trace.py`. The slopes are
  clear, the names small: no older edition is needed for the reading.
- **Crops:** `reading_crops.py` (px of the picture at half its size) reads `work/titus-mountain/picture.png`, the PDF's page drawn 8,979 px wide.
- **Truth:** "Download Conditions Report" on https://www.titusmountain.com/conditions, a PDF remade every day with live text: 54 trails, glades and
  parks with their ratings, by chair, on three mountains (Lower, Middle, Upper). Harvey's Road and Partridge Point are to be looked for on the map.
- **OpenStreetMap:** 50 runs and all eight chairs: `osm_check.py fetch titus-mountain --bbox 44.735,-74.275,44.785,-74.205`.

Next on the list by number of trails: Burke Mountain (VT), Afton Alps (MN), Sleeping Giant (WY), Silverton (CO), Le Massif (QC), Cascade Mountain
(WI), Bromley (VT), Beaver Mountain (UT), Sierra-at-Tahoe (CA), Mountain Creek (NJ), Mount Aurora Skiland (AK), Brundage (ID), Black Mountain of
Maine, White Pass (WA).
