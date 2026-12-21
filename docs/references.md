# References

Add each source when it is first used, and say what it's used for. Mark anything not yet checked.

## Used

- Bell, I. H., Wronski, J., Quoilin, S., Lemort, V. (2014). Pure and pseudo-pure fluid thermophysical property
  evaluation and the open-source thermophysical property library CoolProp. *Industrial & Engineering Chemistry
  Research*, 53(6), 2498–2508. Used for R-134a properties in `calcs/`.
- Esposito, A. *Fluid Power with Applications*. Pearson. Its vane pump displacement formula is compared in
  [functional-design.md](functional-design.md#displacement).
- Ansys Granta EduPack 2026 R1, Level 3 database. Materials screening and ranking in
  [materials.md](materials.md#selection-in-granta).
- Ansys Granta help, *Pass criteria for the stage (Pass when)*: "any part of record" vs "whole record" within
  selection, default "any part"
  (<https://ansyshelp.ansys.com/public/Views/Secured/Granta/v251/en/Selector/sel_edu/pass_criteria.html>), and
  *Default application settings*
  (<https://ansyshelp.ansys.com/public/Views/Secured/Granta/v261/en/Edu_Pack_Help/sel_edu/default_application_settings.html>).
  Used in [materials.md](materials.md#approach).
- Granta EduPack tutorial videos, YouTube playlist <https://www.youtube.com/playlist?list=PLtt6-ZgUFmMK4aApOU0A85CvaJ_udGDCe>.
  Suggested viewing order from the "Granta Video List" spreadsheet, with each video's number in the playlist:
  1. Basic Materials Selection (#10): <https://www.youtube.com/watch?v=ns1R5WSfz94>
  2. Main Toolbar (#5): <https://www.youtube.com/watch?v=SWF5wg3_wbw>
  3. Creating Charts (#1): <https://www.youtube.com/watch?v=oVH2r8tJrp8>
  4. Limit Stage (#3): <https://www.youtube.com/watch?v=PXNsSB4BHdI>
  5. Tree Stage (#4): <https://www.youtube.com/watch?v=AsZ7Px64s-o>
  6. Formatting Charts (#2): <https://www.youtube.com/watch?v=hNA5DBNwm1I>
  7. Advanced Charts (#6): <https://www.youtube.com/watch?v=RaFOvfQXLhM>
  8. Searching (#12): <https://www.youtube.com/watch?v=F7yDDxinbfQ>
  9. Browse Part 1: The Structure (#8): <https://www.youtube.com/watch?v=3CJ-cejsXFQ>
  10. Browse Part 2: The Data (#7): <https://www.youtube.com/watch?v=m5CJJh8LyYc>
  11. Browse Part 3: The Links (#9): <https://www.youtube.com/watch?v=mxsvdYGp4S0>
  12. Basic Eco Audit (#11): <https://www.youtube.com/watch?v=9qlw7JroxRY>
  13. Enhanced Eco Audit (#14): <https://www.youtube.com/watch?v=hGLL7waaiNg>
  14. Hybrid Material Synthesizer (#13): <https://www.youtube.com/watch?v=x7f2VxFrYxk>
  15. Part Cost Estimator (#15): <https://www.youtube.com/watch?v=-QOfJY89Rpw>
- Blackmer LGL3021 sliding-vane pump (LPG), materials table: ductile iron ASTM A536 casing, heads and rotor; cast
  iron ASTM A48 liner and discs; high-tensile steel shaft; Duravane vanes. Read through a search summary because the
  page blocked direct access (verify):
  <https://www.psgdover.com/blackmer/products/sliding-vane-pumps/lgl-series-sliding-vane-pumps/lgl3021-sliding-vane-pumps>.
  Used in [materials.md](materials.md#viable-material-families).
- Procon rotary vane pumps: carbon-graphite vanes, liners and bearings; brass or stainless housings; stainless rotor
  and shaft in some series. Procon catalog:
  <https://www.acomee.com.mx/catalogos/catalogosp/PROCON-PRODUCTS%20PUMPS%20CATALOG.pdf>; distributor listing:
  <https://www.raptorsupplies.com.au/p/procon/4-series-rotary-vane-pumps>.
- Rotary refrigerant compressor patents: high-speed tool steel vanes, nitrided or CrN/DLC coated, against gray or
  alloy cast iron; HFC refrigerants lubricate poorly. US 8,939,742 (steel and cast iron sliding materials),
  US 9,169,526, US 9,644,245; US 2013/0118651 (alloy cast iron vane).
- Liquid refrigerant pump literature (read through search summaries, verify against the documents): Buffalo Pumps
  refrigerant pumps, low-temperature ductile iron or cast steel casing with cast iron impeller, services include
  R-134a (<https://buffalopumps.com/index.php/download_file/view/1373/86>); Hansen HERMETIC CAM/CNF canned-motor pumps,
  ductile iron casing, rated −60 °F to 194 °F
  (<https://static1.squarespace.com/static/568fc9bac21b86decbc1965f/t/56eab26e07eaa03f5db7fed4/1458221680724/HermeticPump_bulletin.pdf>);
  Cornell CB refrigeration pumps, ductile iron with 304 stainless shaft
  (<https://www.keepsupply.com/2cb-4-2-3-1800-cornell-pump-2cb-close-coupled-pump-3hp-1800-rpm>). Used in
  [materials.md](materials.md#check-against-refrigerant-pumps).
- Rotary vane compressor patents: cast iron cylinder with steel or cast iron rotor and cast iron side plates (US
  4,526,524; US 5,356,277); aluminium body cast around a sintered iron liner (US 5,133,652); nodular iron vanes (US
  9,644,245).
- Young, W. C., Budynas, R. G. (2002). *Roark's Formulas for Stress and Strain*, 7th ed. McGraw-Hill. Table 11.2,
  cases 10a and 10b: a solid circular plate under uniform pressure, edge simply supported or fixed. Used for the
  containment can's end in the [CAD check](functional-design.md#cad-check). The formulas are not yet checked against
  the book (check).
- ASTM A240, *Chromium and Chromium-Nickel Stainless Steel Plate, Sheet, and Strip*. Minimum yield of 316,
  30,000 psi, used as the yardstick for the can in the [CAD check](functional-design.md#cad-check) (check).
- NEMA MG 1, *Motors and Generators*. The 56C face: 4.500 in pilot (AK), 5.875 in bolt circle (AJ), 0.625 in shaft
  (U). Used to identify the motor in the [CAD check](functional-design.md#cad-check) (check).
- SAE J1926-1, straight-thread O-ring ports, and the standard tap drills for UN threads: 1-5/16-12 (the −16 port) takes
  a 1-15/64 in (1.234 in) drill and 1-5/8-12 (the −20 port) a 1-35/64 in (1.547 in) drill. Used to read the housing
  ports in the [CAD check](functional-design.md#cad-check). From memory, not yet checked against the standard or a
  tap drill chart (check).
- build123d, a Python CAD library on the OpenCascade kernel (<https://github.com/gumyr/build123d>). Reads the STEP
  files in [calcs/cad_check.py](../calcs/cad_check.py).
- OpenFOAM v2606 (<https://www.openfoam.com>), in the macOS build of openfoam-app 2.3.0
  (<https://github.com/gerlero/openfoam-app>). Meshes (snappyHexMesh) and solves (simpleFoam, k-ω SST) the
  [CFD of the port passages](functional-design.md#cfd-port-passages) in [calcs/cfd_ports.py](../calcs/cfd_ports.py).
- Menter, F. R. (1994). Two-equation eddy-viscosity turbulence models for engineering applications. *AIAA Journal*,
  32(8), 1598–1605. The k-ω SST turbulence model used in the [CFD](functional-design.md#cfd-port-passages).
- PyVista (<https://pyvista.org>), on VTK. Reads the OpenFOAM results and draws the
  [CFD](functional-design.md#cfd-port-passages) pictures in `docs/figures/cfd/`.
- Loss coefficients for the CFD hand check: 0.5 for a sharp-edged entry and 1.0 for an exit into a large space, with
  the Blasius friction factor 0.316 Re^−0.25 for a smooth pipe, as in standard fluid mechanics texts (for example
  White, *Fluid Mechanics*, chapter 6). From memory, not yet checked against the book (check).
- text-to-cad (<https://github.com/earthtojake/text-to-cad>), version 0.11.11, 0.11.21 on 2026-12-03 and 0.11.30 on
  2026-12-19. A second STEP reader for the [CAD check](functional-design.md#cad-check): the same sizes and overlap
  volumes. On 0.11.30 the [running model](functional-design.md#running-motion) and the
  [motor fit](functional-design.md#fit-on-the-teams-adapter) were built again from scratch and give the same results:
  the same motor fit table, and the same 30 fixed overlaps at every point of the turn. It builds with the same
  build123d (0.13.0) and OpenCascade (OCP 8.0.1.1.0) as `uv.lock`.
- Fastenal, *Mechanical Properties of Inch Fasteners* (rev. 2009-08-25,
  <https://crafter.fastenal.com/static-assets/pdfs/Mechanical_Properties_of_Inch_Fasteners.pdf>), read 2026-12-08.
  ASTM A574 socket head cap screws up to 1/2 in: proof stress 140,000 psi, minimum tensile strength 180,000 psi
  (135,000 and 170,000 psi above 1/2 in). The PDF's text came out jumbled, so the rows were matched by their size
  ranges (check against ASTM A574 Table 2; McMaster-Carr's current listings give 170,000 psi tensile). Used for the
  [screw torques](bom.md#screw-torques).
- Budynas, R. G., Nisbett, J. K. *Shigley's Mechanical Engineering Design*. McGraw-Hill. Eq. 8-27 (torque T = K F d,
  K = 0.20) and Eq. 8-31 (preload 0.75 × proof load for a reused joint); Table A-24 (gray cast iron: shear modulus of
  rupture 40 kpsi against 31 kpsi tensile for ASTM 30). Used for the [screw torques](bom.md#screw-torques). From
  memory, not yet checked against the book (check).
- FED-STD-H28/2 and ASME B1.1, as in *Machinery's Handbook*: the shear area of a tapped thread, and the class 3A and 2B
  thread limits for 1/4-20, 5/16-18 and 3/8-16. Used for the strip check in [bom.md](bom.md#screw-torques). From
  memory (check).
- Ductile Iron Society, *Ductile Iron Data for Design Engineers*: the shear strength of ductile iron is about 0.9 ×
  its tensile strength. Used for the strip check in [bom.md](bom.md#screw-torques). From memory (check).
- ASME B18.2.2 (3/8 in hex and jam nut heights, 0.337 and 0.227 in at most), ASME B18.22.1 (3/8 in SAE flat washer,
  0.080 in thick at most), ASME B18.8.2 (hardened ground dowel pins) and ANSI B17.1 (key sizes against shaft
  diameter). Used in [bom.md](bom.md). From memory (check).
- ASME B18.8.2 and NEMA MG 1 as the team's tolerance workbook uses them: a 3/16 in hardened ground dowel pin, standard
  series, is Ø0.1876–0.1878 in and ±0.010 in long, with a Ø0.1870–0.1875 in hole for a press fit; the 56C pilot is
  Ø4.500 +0/−0.003 in, with 0.004 in TIR from the motor shaft to it. Used in the
  [tolerance analysis](manufacturing.md#tolerance-analysis). The team's values, not checked against the standards
  (check).
- openpyxl, a Python library for Excel files (<https://openpyxl.readthedocs.io>). Reads the team's tolerance workbook
  in [calcs/tolerance_stacks.py](../calcs/tolerance_stacks.py).

## Motor catalogs

Read through search summaries of distributor listings on 2026-12-01. The makers' pages (weg.net, baldor.com) didn't
load, so every value here is to check against the makers' data sheets. Used for [D35](decisions.md) and
[calcs/motor_sizing.py](../calcs/motor_sizing.py).

- WEG 00236ET3E56C-S: 2 hp, 2-pole, 3520 RPM at full load, 56C C-face with feet (some listings say 56HC), TEFC, IP55,
  208–230/460 V, 5.46–4.94/2.47 A, service factor 1.15 (1.00 at 208 V), Class F, NEMA Premium, 0.625 in shaft. About
  $448–526 each. Witmer Motor Service
  (<https://www.witmermotorservice.com/00236et3e56c-s-weg-2hp-general-purpose-electric-motor-3600rpm/item/00236et3e56c-s>),
  Factorymation (<https://www.factorymation.com/00236ET3E56C-S>), Caldwell Motors
  (<https://www.caldwellmotors.com/products/weg-00236et3e56c-s-2-hp-3600-rpm-56c-tefc-three-phase-motor>),
  KG Power Systems
  (<https://store.kgpowersystems.com/products/00236et3e56c-s-weg-motor-2-hp-3600-rpm-3-phase-60-hz-56hc-frame-foot-mount-tefc-230-460-v>).
- Baldor VEM3555: 2 hp, 3490 RPM at full load, 56C C-face, TEFC, 208–230/460 V, 5.3–5/2.5 A, service factor 1.15,
  Class F, 0.625 in shaft, Super-E. Listings disagree on whether it has feet. About $1,075 each. Baldor information
  packet (<https://www.baldor.com/api/products/VEM3555/infopacket>), Motion
  (<https://www.motion.com/products/sku/04175911>), MRO Supply
  (<https://www.mrosupply.com/electric-motors/25712_vem3555_baldor/>).
- Baldor EM3555: the same motor on a 56 frame with a rigid base and no C-face, so it doesn't fit the 56C adapter.
  Baldor catalog (<https://www.baldor.com/catalog/EM3555>), MRO Supply
  (<https://www.mrosupply.com/electric-motors/25760_em3555_baldor/>).

## Supplier sources

Read on 2026-12-08 for the [vendors](bom.md#vendors) of the bought parts, and checked against the pages the same day.
Where a page refused automated reading, the claim rests on a search summary and says so.

- KTR, catalog section *Magnetic couplings*, catalog pages 210–223, undated
  (<https://www.ktr.com/fileadmin/ktr/media/Tools_Downloads/kataloge/06_magnetic_couplings.pdf>). Read directly. MINEX-S
  with a stainless can, sizes SA 22/4 to SB 60/8: torque, materials, can PN/Pmax by size (SA 60/8: 40/60 bar),
  bores and an ordering example. Hastelloy cans from size 75/10 (25/37.5 bar). Overview: stainless cans "up to 90
  bar depending on size".
- KTR, *MINEX-S with containment shroud made of stainless steel or Hastelloy*, operating and assembly instructions
  KTR-N 46510 EN, edition 10, 2020 (<https://www.ktr.com/dam/jcr:9b45bffc-5cb9-4adf-9978-b3a34a38d45d/46510EN000000.PDF>).
  Read directly. Table 1: dimensions of SA 22/4 to SB 60/8, stainless cans only. Selection data: can pressure 16 bar,
  25 bar for Hastelloy; NdFeB to 150 °C, Sm2Co17 to 300 °C; 3600 RPM with KTR's standard metal cans. Its 16 bar
  disagrees with the catalog's size table, to confirm with KTR. Product pages:
  <https://www.ktr.com/us/en/products/minex-s-magnetic-couplings-with-containment-shroud/> (stainless 0.15–14 N·m,
  Hastelloy 10–1,000 N·m).
- jbj Techniques, *Permanent magnetic couplings* catalog
  (<https://pdf.directindustry.com/pdf/jbj-techniques-limited/permanent-magnetic-couplings-power-transmission-no-mechanical-connection/15183-632383.html>):
  3–600 N·m, stainless cans below 30 bar, polymer cans below 10 bar, 3600 RPM. From a search summary; the catalog
  pages refused automated reading.
- AutomationDirect, WEG 00236ET3E56C-S at $469.00, 5 in stock, made in Mexico, 56HC frame
  (<https://www.automationdirect.com/pn/00236ET3E56C-S>). Read directly.
- MRO Supply, WEG 00236ET3E56C-S at $511.69 each, no stock shown
  (<https://www.mrosupply.com/motors/2853307_00236et3e56c-s_weg/>). Read directly.
- Metallized Carbon Corp. (Metcar), press release on custom carbon-graphite vanes, rotors and end plates for rotary
  pumps, made to customers' prints in several grades (<https://machinerylubrication.com/Articles/Print/28563?id=28563>).
  From a search summary. Metcar's own pages (<https://www.metcar.com/en-us/industry/industrial>) list pump bearings
  and metal-impregnated grades but no vanes and no antimony grade.
- Helwig Carbon Products, Milwaukee, company profile: carbon-graphite vanes, rotors, bearings, bushings, seals and end
  plates for pumps (<https://www.helwigcarbon.com/wp-content/uploads/2020/08/Company-Profile.pdf>). From a search
  summary.
- Marco Rubber, *What O-rings do you need for air conditioning?*, 2025-07-08 (<https://www.marcorubber.com/blog/?p=678>).
  Read directly. HNBR: "excellent resistance to R134a ... as well as ... PAG and POE"; its chart rates EPDM good with
  R-134a and POE, neoprene good and fair, FKM fair (verify) with R-134a. A seller's guide, not Parker's data.
- Holo-Krome, product standard for alloy steel low-head socket cap screws, REV-01, 2011
  (<https://www.globalindustrial.com/site/images/holokrome/lowhead.pdf>): ASME B18.3 dimensions, ASTM A574 material,
  ASTM F835 mechanical properties. From a search summary (check the current standard).
- Nu-Calgon, Product Bulletin 3-68, *Emkarate RL Lubricants*
  (<https://resource.bakerdist.com/is/content/Watscocom/Gemaire/nu-calgon_4314-64_article_1372691419658_en_ss.pdf?fmt=pdf>).
  Read directly: POE oils "designed specifically for use with HFC refrigerants"; RL32-3MAF approved by Copeland. It
  gives no package part numbers. Nu-Calgon 4314-66 is the gallon (Zoro, <https://www.zoro.com/k/ultra-32-3maf/>) and
  4314-64 the quart; Copeland 2311777 is RL32-3MAF in a gallon. All three from search summaries.

## Bought-part drawings

Read on 2026-12-10 for the drawings of the bought parts ([D49](decisions.md), [D50](decisions.md)), made by
[cad/drawings/bought_parts.py](../cad/drawings/bought_parts.py). Where a page refused automated reading, the claim
rests on a search summary and says so.

- KTR's catalog p. 214 and KTR-N 46510 EN Table 1 ([supplier sources](#supplier-sources)): every size of the SA 60/8
  on drawings R3-10, R3-11 and R3-12. KTR-N 46510 also gives the set screws (Table 4: M5 at 2 N·m in the internal
  rotor, M6 at 4.8 N·m in the external rotor, 18 and 42 in·lbf), the can screws (Table 5: 8 × M5, A2-70, 5.1 N·m,
  45 in·lbf), and says the can seals with "the O-ring or the flat seal", chosen by the user to suit the medium.
- WEG's STEP of the 00236ET3E56C-S ([vendor CAD](#vendor-cad)): every size on drawing R3-14, measured by the script.
- McMaster-Carr product pages, read: 98381A505, dowel pin, alloy steel, 3/16 × 1/2 in, diameter 0.0001–0.0003 in
  over nominal, Rockwell C47 minimum, ASME B18.8.2, double shear 5,900 lbf
  (<https://www.mcmaster.com/product/98381A505/>); rounded machine keys, 1008–1045 carbon steel, undersized
  (−0.002/0 in), ASME B17.1 Class 1: 98870A696, 3/16 × 3/16 × 1/2 in (<https://www.mcmaster.com/products/keys/width~3-16>),
  and 98870A664, 1/8 × 1/8 × 1 in (<https://mcmaster.com/products/keys/width~0-125>). The 3/16 in dowel page lists
  lengths only up to 7/8 in (<https://www.mcmaster.com/dowel-pins/diameter~3-16/>), and no 316 rounded keys come in
  these sizes (<https://www.mcmaster.com/pins/rounded-machine-keys/>).
- Zoro Select 18R150DPSO (Zoro item G1473403): dowel pin, alloy steel, 3/16 × 1-1/2 in, ASME B18.8.2, pack of 100
  (<https://www.zoro.com/zoro-select-dowel-pin-alloy-stl-316x1-12-l-pk100-18r150dpso/i/G1473403/>). From a search
  summary; the page refused automated reading (check before ordering).
- Canyon Components, a Parker distributor: product page for Parker N1239-70, HNBR, 70 Shore A, −26 °F to 300 °F
  (<https://www.canyoncomponents.com/product/n1239-70-or-010>), and its datasheet, "well suited for refrigerant
  service, including R134a", with no mention of POE (<https://www.canyoncomponents.com/datasheets/n1239-70>). Read
  directly. Parker's own pages refused automated reading. The part number 2-243 N1239-70 follows Parker's usual form,
  size then compound (check with Parker).
- Canyon Components, AS568 size chart (<https://www.canyoncomponents.com/as568-sizing-chart>): -243 is 4.109 ±0.028
  in inside diameter and 0.139 ±0.004 in cross-section. Read directly; a distributor's chart (check against AS568).
- fasten.it, ASME B18.2.2 Table 4, hexagon nuts and hexagon jam nuts, 2010 edition
  (<https://fasten.it/norms/norm/asme_b18.2.2_table_4>), read directly on 2026-12-10: the 3/8 jam nut on drawing
  R3-23, 0.551–0.562 in across flats, 0.628–0.650 in across corners, 0.210–0.227 in thick. A distributor's copy of
  the standard's table, and an older edition than the current B18.2.2-2022 (check against the standard).
- AmesWeb, Type A plain washers, preferred sizes, per ASME B18.21.1-2009
  (<https://amesweb.info/Fasteners/Washers/Type-A-Plain-Washers-Dimensions-Chart.aspx>), read directly on
  2026-12-10: the 3/8 N washer on drawing R3-24, bore 0.406 +0.015/−0.005 in, outside 0.812 +0.015/−0.007 in,
  thickness 0.065 in (0.051–0.080). B18.21.1-2009 took in B18.22.1, the standard the BOM names. A secondary chart
  (check against the standard).
- The team's B-size drawing template, an Onshape DXF received 2026-12-10
  ([received 2026-12-10](#received-2026-12-10)), kept as received in `cad/drawings/2026-12-10/template/`.

## Cost estimate sources

Found on 2026-12-10 for the [rough cost per pump](economics.md#rough-cost-per-pump). Most prices for the bought and
made parts aren't published; where a page refused automated reading, the claim rests on a search summary and says so.
The motor prices are under [supplier sources](#supplier-sources) and the material prices in
[materials.md](materials.md) (Granta).

- Fabcon, *CNC Machining Hourly Rates 2026: Complete US Pricing Guide*, last updated 2026-04-17
  (<https://fabcon.com/articles/?p=302>). Read directly. CNC lathe about $50–100/h, 3-axis mill $35–60/h,
  production work $70–150/h. A machining vendor's article that quotes third-party sources and gives no method of its
  own (check). Used for the shop rate.
- Global Sources, *Magnetic coupling suits drive pumps*, model RM-04-01, $300, 2023, torque not given
  (<https://www.globalsources.com/knowledge/magnetic-coupling-suits-drive-pumps/>). From a search summary (check).
  The low end of the coupling price.
- IndiaMART, *Magnetic Couplings* listings (<https://m.indiamart.com/impcat/magnetic-couplings.html>): a 4 in
  disc-type permanent magnetic coupling, 5 N·m (44 in·lbf), 1,000 RPM, ₹125,000, no can stated. From a search summary
  (check). The high end of the coupling price, converted at 88 ₹/$ (check the rate).
- Dandong Foundry, gray iron sand castings listed at 1.20–1.31 USD/kg (about $0.54–0.59/lb), undated, terms not stated
  (<http://www.iron-foundry.com>). From a search summary (check). Below our $1.00/lb low end, which allows for a US
  foundry.
- Alibaba.com Seller Blog, *Nitriding Surface Hardening: Technical Guide for B2B Suppliers*, 2026
  (<https://seller.alibaba.com/blogs/2026/southeast-asia/metalworking/nitriding-surface-hardening-guide-alibaba-b2b>):
  gas nitriding about $10–50 per part at high volume, with no source given. From a search summary (check). Used for
  the rotor's nitriding.
- Zoro listings, for the check against market prices: a Fluid-o-Tech stainless rotary vane pump, 9.9 GPM, $870.99
  (<https://zoro.com/fluid-o-tech-rotary-vane-pump-stainless-steel-99-gpm-lo1800cn0nv0000/i/G9347186>), and an
  Oberdorfer 1 hp stainless magnetic-drive gear pump, $8,481.99
  (<https://www.zoro.com/oberdorfer-1-hp-stainless-steel-magnetic-drive-gear-pump-115230v-sm21016cwm1-n47/i/G7890093>).
  Zoro refused automated reading, so both rest on search summaries (check).
- No price was found for HVOF coating, assembly labour, casting patterns or the carbon-graphite parts. Those inputs
  are our estimates.

## Course material

Lecture files received 2026-12-03 as a Google Drive download, and the deliverables handout as a PDF on 2026-12-10.
They are kept in `course/`, which git ignores: the repo is public, and the GE deck below is marked non-public. Their
content is written into the docs in our own words.

- Course handout, *Final Report and Presentation* (`course/final-report-and-presentation.pdf`, 2 pages, headed ME500;
  received as *ME559 - Final Documentation and Presentation*). What is due on the day of the final presentation: CAD,
  part and assembly drawings on paper, the digital team folder, and the 10-minute talk, and how they are judged. Its
  content was first recorded on 2026-10-29; the PDF was checked against that record on 2026-12-10 and nothing was
  missing. Used in [final deliverables](requirements.md#final-deliverables).
- ME559 lecture, *Tolerance Analysis* (`course/tolerance-analysis.pptx`, 13 slides). What a tolerance and a
  tolerance analysis are; the three methods, worst case, root sum square (RSS) and Monte Carlo; a tolerance vector
  loop to get the mean, worst-case and RSS clearance; SolidWorks TolAnalyst, which needs the dimensions and
  tolerances in the 3D model; links to three videos. It is the "class method" the team's stacks follow. Used in
  [manufacturing.md](manufacturing.md#tolerance-analysis).
- Course lecture, *An Introduction to the Fundamentals of Geometric Dimensioning & Tolerancing (GD&T)*, pages 1–38
  of *GD and T notes* (`course/gd-and-t-notes.pdf`, scanned slides with no text layer). SLOF (size, location,
  orientation, form), features of size, the relative cost of tolerances, Rule #1 (envelope) and Rule #2 (regardless
  of feature size), MMC and LMC, datums and degrees of freedom, the feature control frame, flatness,
  perpendicularity, parallelism and cylindricity, and a block-with-a-hole drawing taken from ± dimensions to full
  GD&T. Ends with the GD&T Basics symbols chart (gdandtbasics.com). Used in
  [manufacturing.md](manufacturing.md#gdt-from-the-lectures), [economics.md](economics.md#economic-levers) and
  [Q38](open-questions.md).
- Wilson, J. (GE Aviation, Engine Structures), *GD&T Basics (a brief overview): "Rotary Pump" Application*,
  2022-09-22, pages 39–82 of the same PDF. Marked "GE Designated: NON-PUBLIC – may release with approval only", so it
  stays out of git and is only summarized here. The history of Y14.5 and why GD&T beats ± dimensioning; features of
  size and Rule #1; datum reference frames and their order of precedence; form, orientation and position controls,
  RFS and MMC with bonus tolerance; basic dimensions and the datum feature symbol; and the GD&T of a four-vane rotary
  pump (housing, back plate, vanes and rotor). Used in
  [manufacturing.md](manufacturing.md#the-ge-decks-rotary-pump-example).
- Woldman, N. E. *Machinability and Machining of Metals*. Its chart of approximate relative cost against tolerance,
  as reproduced in the GD&T lecture. Edition and publisher not given on the slide; not checked against the book
  (check). Used in [economics.md](economics.md#economic-levers).

## Team notes

Teammates' notes, kept as received in [notes/](../notes/).

### Received 2026-11-05

Word documents. Their numbers are reproduced in [calcs/pressure_cases.py](../calcs/pressure_cases.py) and
[calcs/vane_kinematics.py](../calcs/vane_kinematics.py).

- *Formulas and Calculations* ([notes/formulas-and-calculations.docx](../notes/formulas-and-calculations.docx)):
  derived speeds, centripetal acceleration, sliding distance and Archard wear budget, cycle counts, honed ring bore
  finish. Used in [functional-design.md](functional-design.md#vane-tip-wear) and
  [requirements.md](requirements.md#derived-values). Its wear rate (0.02 µm per km) is corrected there to 0.018 µm
  per 1,000 km. Its 6 vanes and 3.22 in cam bore are illustrative.
- *Key Considerations* ([notes/key-considerations.docx](../notes/key-considerations.docx)): cavitation, vapor lock,
  a 225 psig relief valve plus thermal relief, magnetic coupling, port sizes, lubricant. Used in
  [D33](decisions.md#d33-magnetic-drive), [Q3, Q27 and Q29](open-questions.md), and
  [functional-design.md](functional-design.md#functional-risks).
- *Pump Temp Analysis* ([notes/pump-temp-analysis.docx](../notes/pump-temp-analysis.docx)): a real-fluid operating
  range (−20 °F to 50 °F at the inlet), outlet temperature rise, and the 263 psig idle pressure behind the 300 psig
  rating. Used in [requirements.md](requirements.md#real-fluid-check) and
  [D32](decisions.md#d32-design-pressure-300-psig-from-the-idle-case).

### Received 2026-12-03

Three PDFs and the team's task tracker. The PDFs are the teammates' own notes, not course guidance. None of their
numbers is reproduced in `calcs/` yet; the docs mark them as the team's.

- *Bearings and Rotor Notes* ([notes/bearings-and-rotor-notes.pdf](../notes/bearings-and-rotor-notes.pdf)), one
  page: tolerance the rotor so it never touches the ring; align the two bearings closely, since they sit close
  together; size bearings for radial load and speed; fix the shaft axially at one bearing and let it float at the
  other, with spring travel if needed; thermal expansion and thermal analysis matter less for this assignment than
  tolerances; true position needs basic dimensions tied to a datum. Used in the
  [bearing trade study](functional-design.md#bearing-trade-study), [Q35](open-questions.md) and
  [manufacturing.md](manufacturing.md#drawing-practice-team-notes).
- *Notes from Class* ([notes/notes-from-class.pdf](../notes/notes-from-class.pdf)), one page: drawing practice
  (casting tolerance charts, an 8-sheet drawing for injection-molded parts and the same for investment-cast parts,
  datums, radiused corners, continuous features, no ambiguity, "double dimensioning?", the envelope rule and
  flatness, thermal expansion), a tolerance analysis spreadsheet that checks whether parts collide, the "SKF blue
  book", and tight tolerances on dowel pins. Used in
  [manufacturing.md](manufacturing.md#drawing-practice-team-notes).
- *Manufacturing Processes and Materials* ([notes/manufacturing-processes.pdf](../notes/manufacturing-processes.pdf)),
  received as "FINAL_ Manufacturing Processes": for 01 Housing, 02 Front Cover and 03/05 End Plates, the function,
  process route, rejected alternatives and material, plus CAD changes still to make on the end plates. The "Why is
  Route 1 better" line under the end plates is blank, and page 3 is empty. Used in
  [manufacturing.md](manufacturing.md#process-routes) and [materials.md](materials.md#teams-choices-2026-11-30).
- *R3 Vane Pump – Team Task Tracker*, snapshot of 2026-12-03
  ([notes/team-task-tracker-2026-12-03.xlsx](../notes/team-task-tracker-2026-12-03.xlsx)): 77 tasks in ten groups,
  13 marked done, each with notes and sometimes an owner. The changelog sheet is empty. Two drawings (R3-04 cam ring
  and R3-06 rotor) are noted "Done Dec 1" but not ticked. Used across the docs: changes since the
  [CAD check](functional-design.md#changes-since-the-2026-11-19-snapshot), the
  [team's materials](materials.md#teams-choices-2026-11-30), [process routes](manufacturing.md#process-routes),
  [tolerance analysis](manufacturing.md#tolerance-analysis), the [drawing plan](manufacturing.md#teams-drawing-plan),
  [economics.md](economics.md#cost-model-structure), [D36](decisions.md), and
  [Q2, Q7, Q14, Q27, Q28, Q31, Q33 and Q35–Q39](open-questions.md).

### Received 2026-12-10

- *R3 Vane Pump · Tolerance analysis*, received as `R3_Tolerance_Analysis.xlsx`, first pass of 2026-11-30
  ([notes/tolerance-analysis-2026-11-30.xlsx](../notes/tolerance-analysis-2026-11-30.xlsx)): eight stacks, S1 to
  S8, each worked worst case, RSS and Monte Carlo, with a summary, a method sheet and a sheet of the design changes
  the stacks led to. The Monte Carlo values are pasted in from the team's script (`build_tol.py`, not received).
  Reproduced by [calcs/tolerance_stacks.py](../calcs/tolerance_stacks.py), which matches it, and written up in
  [manufacturing.md](manufacturing.md#tolerance-analysis). It cites the GD&T evaluation workbook and the CAD guide
  v1.1 for its part sizes (neither received). Its sizes match the CAD of 2026-12-08 apart from three, listed in
  [manufacturing.md](manufacturing.md#checked-against-the-locked-cad).
- The team's drawings, Onshape DXF exports, in two batches the same day: R3-00 assembly; R3-01 housing and a second
  machined-housing drawing, R3-01-PC; R3-02 front cover; R3-03 and R3-05 end plates; R3-04 cam ring; R3-06 rotor;
  R3-07 vane; R3-08 shaft; R3-09 bushing; R3-13 motor adapter; the raw castings R3-01-R (with its mold and core
  sheets), R3-02-R and R3-13-R (with its core); the team's B-size template; and an exploded-view draft of 2026-11-15.
  The second batch changed R3-01-PC, R3-01-R and R3-02-R only. Checked in
  [manufacturing.md](manufacturing.md#drawing-check-2026-12-10). The originals aren't in the repo, but the redlines in
  [cad/drawings/2026-12-10/redlines/](../cad/drawings/2026-12-10/redlines/) are the second batch plus a red layer, and
  [cad/drawings/2026-12-10/corrected/](../cad/drawings/2026-12-10/corrected/) has the same drawings with the fixes
  made.

### Received 2026-12-21: the hand-in

The team's submission as handed in, which the user downloaded on 2026-12-21, after the course. Kept as received in
[submission/](../submission/), its folders named as the team named them; the 14 videos and the 43 MB slide deck are
kept on one machine in `media/submission/` (git-ignored), as [AGENTS.md](../AGENTS.md) has it for videos. Its files
are from 2026-12-10, the CAD exported from 2026-12-10T17:06Z to 2026-12-11T04:07Z
([D51](decisions.md)):

- *CAD Models (STEP)*: the assembly, ten made parts one file each, and *CAD FILES WITH STANDARD PARTS*, one file per
  part of the assembly, fasteners included, with a zip of the same 49 files. Listed under [Team CAD](#team-cad).
- *Drawings (PDF)*: the 14 main drawings, R3-00, R3-01-PC, R3-01-CAST, R3-02 (*Front Cover*: R3-02-PC and its
  surface-class sheet), R3-02-CAST, R3-03 to R3-09, R3-13 (R3-13-PC) and R3-13-CAST, made on 2026-12-10 after the
  DXFs we checked that day; and the 11 bought-part drawings, the same files as
  [cad/drawings/bought/](../cad/drawings/bought/) ([D49](decisions.md)). R3-01, the housing's surface-class sheet,
  isn't among them. Checked in [manufacturing.md](manufacturing.md#drawing-check-2026-12-21).
- *Final Presentation (PDF)*: *R3_Final_Presentation.pdf*, 21 slides, and the deck it came from
  (*R3_Vane_Pump_main.pptx*, in `media/submission/`, with speaker notes on 16 slides). Neither gives a cost per pump
  ([economics.md](economics.md#rough-cost-per-pump)). The slides give the team's 0.795 in³/rev, 12.4 GPM theoretical
  and 10.5 GPM at 85%; some of their details differ from the CAD: the adapter's bolt circle as Ø6.75 in (Ø8.200 in
  the CAD), the cam ring from tube (bar in [D40](decisions.md)), the ring dowels pressed into the rear plate (loose
  in the CAD), and a can with an O-ring groove (the drawn can has none).
- *Supporting Documentation (PDF)*, compared with the repo on 2026-12-21 (the disagreements are the team's figures,
  not checked further):
  - *Design_calculations.pdf*: the team's own design calculations, not our
    [design-calculations.pdf](design-calculations.pdf), though it reuses many of the repo's results. It adds checks
    the repo doesn't have: vane bending, housing hoop stress and the shaft's critical speed (team's figures, check).
  - *Fastener_calculations.pdf*: the fastener and thread calculations the tracker cited. The same method, thread-strip
    check and joint sizes as [calcs/bom.py](../calcs/bom.py), but with the Grade 5 proof stress (85,000 psi) for the
    ASTM A574 screws ([D47](decisions.md)), so its torques are lower than the [BOM](bom.md#screw-torques)'s; R3-00
    gives neither. It calls the keys 316 stainless, where [D49](decisions.md) has carbon steel.
  - *Vane_calculations.pdf*: vane travel, displacement and flow ripple. Its 0.795 in³/rev comes from the ring's width
    and bore radius with no vane-thickness term; the repo's 0.754 in³/rev
    ([displacement.py](../calcs/displacement.py)) took off the vanes' own volume. Counted exactly from the CAD, with
    its under-vane grooves, the team's figure is right
    ([swept volume](functional-design.md#swept-volume-of-the-cad)).
  - *Pump Temp Analysis.pdf*: the same text as [notes/pump-temp-analysis.docx](../notes/pump-temp-analysis.docx).
  - *Manufacturing Processes.pdf*: the final version of
    [notes/manufacturing-processes.pdf](../notes/manufacturing-processes.pdf), with routes for every made part. It
    still gives EN-GJS-350-22-LT for the housing and cover ([D37](decisions.md) chose A536 60-40-18, as the drawings
    do) and A356-T6 aluminium for the adapter ([D44](decisions.md) chose gray iron A48 Class 30).
  - *Tolerance-stacks.xlsx*: our [tolerance-stacks.xlsx](tolerance-stacks.xlsx), saved again, every value the same.
  - *Variable Studio Values from Onshape.xlsx*: the Onshape model's 55 parameters. The values the model uses match
    the CAD check and the stacks.
  - *Material-comparison.pdf*: the same file as [material-comparison.pdf](material-comparison.pdf).
  - *Screenshots from Granta*: the same 19 files as [figures/granta/](figures/granta/), loose and as a zip.
  - *Cool Videos* (in `media/submission/`): the CFD and animation videos, most of them made by this repo's scripts.

### Received 2026-12-21: a later export

The user also exported the team's Onshape document again on 2026-12-21, after the course: its CAD is listed under
[Team CAD](#team-cad), and its drawings, as DXF, are kept as received in
[cad/drawings/2026-12-21/](../cad/drawings/2026-12-21/): the 14 handed in, R3-01 (the housing's surface-class
sheet, not handed in), and the team's B-size template, as DXF and as an AutoCAD template (`R3 ANSI B.dwt`). They are
the sheets handed in, but for R3-01-CAST and R3-02-CAST, whose general tolerance went from ±0.005 in to ±0.021 in, and
R3-00, whose BOM rows 17 to 24 lost their descriptions in the export
([drawing check](manufacturing.md#drawing-check-2026-12-21)).

### Team files not in the repo

The tracker cites these. They aren't available to the repo (2026-12-03), so their results are quoted from the
tracker and marked as the team's. The tolerance workbook came on 2026-12-10 ([above](#received-2026-12-10)).

- The tolerance analysis document, first version 2026-12-01.
- The team's CAD guide v1.1, which the tolerance workbook cites for part sizes.
- The GD&T evaluation workbook, first pass 2026-11-30.
- Drawings R3-04 Cam Ring and R3-06 Rotor, Rev A reference PDFs, 2026-12-01 (the DXF exports of 2026-12-10 replace
  them, [above](#received-2026-12-10)).
- The fastener and thread calculations (in the hand-in since 2026-12-21, [above](#received-2026-12-21-the-hand-in)).
- The shaft fatigue (Goodman) check.
- The part cost estimates and unit cost summary.

## Team CAD

Onshape exports from teammates, kept as received in [cad/](../cad/).

- **The hand-in**, in [submission/CAD Models (STEP)/](../submission/) ([received](#received-2026-12-21-the-hand-in)),
  the design as handed in ([D51](decisions.md)):
  - *Mag_pump_assembly*, the assembly, exported 2026-12-10 (Onshape's time stamp 2026-12-10T17:12:04Z). The same
    design as the export of 2026-12-10 below, exactly: every part's volume and every surface, and every table of the
    [CAD check](functional-design.md#the-hand-in-and-the-later-export). Used by
    [calcs/cad_check.py](../calcs/cad_check.py), [calcs/bom.py](../calcs/bom.py),
    [calcs/cost_estimate.py](../calcs/cost_estimate.py) and [calcs/casting_stock.py](../calcs/casting_stock.py).
  - Ten made parts, one STEP each (2026-12-10T17:06:50Z), and *CAD FILES WITH STANDARD PARTS*, one STEP for each
    part of the assembly (2026-12-11T04:07:55Z): each the same as its part in the assembly.
- **A later export**, from the same Onshape document on 2026-12-21 between 00:26 and 00:34 local time (Onshape's time
  stamps 2026-12-21T05:26Z to 05:34Z), after the course ([received](#received-2026-12-21-a-later-export)):
  - *Mag_pump_assembly*, the assembly
    ([cad/2026-12-21__Mag_pump_assembly.step](../cad/2026-12-21__Mag_pump_assembly.step)), from Onshape's newer STEP
    writer (HOOPS Exchange 2026.8). It names every product "0" and leaves the parts used once as unnamed solids,
    with their names only on the solids' STEP entities, and it splits some round faces at their seams;
    [calcs/cad_check.py](../calcs/cad_check.py) reads both ways (`load()`). The same 24 parts, 49 in all, as the
    hand-in, in the same places and the same sizes: every plane, cylinder, cone and torus of every part matches but
    the housing's drafted outside wall, which Onshape rebuilt: 62.044 in² against 62.046. Nothing is redesigned
    ([CAD check](functional-design.md#the-hand-in-and-the-later-export)).
  - *Mag_pump_parts*, one of each of the 12 parts the team makes
    ([cad/2026-12-21__Mag_pump_parts.step](../cad/2026-12-21__Mag_pump_parts.step)): the same as in the assembly,
    each within 0.0002 in³ (`cad_check.py --parts`). It carries no class colours.
  - *Purchased_Parts*: the inner and outer magnet hubs, the can and the motor
    ([cad/2026-12-21__Purchased_parts.step](../cad/2026-12-21__Purchased_parts.step)), the same as in the assembly.
    They are the team's placeholders; the bought parts' own drawings are in
    [cad/drawings/bought/](../cad/drawings/bought/) ([D49](decisions.md)).
  - The raw castings, *Raw housing*, *Raw front cover* and *Raw Adapter*, and their mold splits, *Sand Casting 01*,
    *Sand-casting 02* and *Sand-cast 13* (each casting with its mold halves and cores) and *Housing Assembly*,
    *End cap assembly* and *cast assembly 13* (the same, from the newer writer, the casting left out)
    ([cad/2026-12-21__castings/](../cad/2026-12-21__castings/), names as received). New: on 2026-12-10 the castings
    were drawn only ([R3-01-R, R3-02-R, R3-13-R](#received-2026-12-10)), and the hand-in has them only as drawings
    (R3-01-CAST, R3-02-CAST, R3-13-CAST). Measured against the hand-in's machined parts by
    [calcs/casting_stock.py](../calcs/casting_stock.py) ([raw castings](manufacturing.md#raw-castings-2026-12-21)).
  - Not kept, as copies of files already here: *Classing* (exported again, its face classes the same as the
    2026-12-10 file below on every face) and the classed copy that
    [calcs/surface_classing.py](../calcs/surface_classing.py) wrote, imported into Onshape and exported again as
    STEP and Parasolid (`2026-12-10__Mag_pump_parts_classed.step` and `.x_t`): Onshape joined 2 of its 602 faces,
    and every face that matches has the class the script gave it (compared with `surface_classing.read()` on
    2026-12-21). So the classed copy was imported into the Onshape document by 2026-12-21. The hand-in has no
    classing file, so whether the team took up its key isn't shown ([Q45](open-questions.md)).
- *Mag_pump_assembly*, exported 2026-12-10 at 15:40 local time (Onshape's time stamp 2026-12-10T20:40:34Z), the
  the same design as the hand-in's assembly, exported earlier that day: the assembly only
  ([cad/2026-12-10__Mag_pump_assembly.step](../cad/2026-12-10__Mag_pump_assembly.step)), received 2026-12-10. The
  team's second revision of the design locked on 2026-12-08 ([D45](decisions.md)); its 12 made parts match the
  *Classing* parts file below. Measured by [calcs/cad_check.py](../calcs/cad_check.py) and written up in the
  [CAD check](functional-design.md#cad-check), with what changed since 2026-12-09. Used by the text-to-cad models in
  [cad/models/](../cad/models/). The calcs read the hand-in's assembly since 2026-12-21, which has the same
  geometry.
- *Classing*, a parts file exported 2026-12-10 (Onshape's time stamp 2026-12-10T07:47:42Z): one of each of the 12
  parts the team makes, with every face coloured by class
  ([cad/2026-12-10__Mag_pump_parts_classing.step](../cad/2026-12-10__Mag_pump_parts_classing.step)), received
  2026-12-10 as `Classing.step`. Against the 2026-12-09 assembly, the housing, the rear end plate and the motor
  adapter have changed; the 2026-12-10 assembly has all 12 parts as here
  ([CAD check](functional-design.md#changes-since-the-2026-12-09-snapshot)). Its classing is checked and finished by
  [calcs/surface_classing.py](../calcs/surface_classing.py) ([manufacturing.md](manufacturing.md#surface-classing)),
  which writes a classed copy,
  [cad/2026-12-10__Mag_pump_parts_classed.step](../cad/2026-12-10__Mag_pump_parts_classed.step). That copy isn't as
  received: it is the team's file with only the face colours changed.
- *Mag_pump_assembly*, exported 2026-12-09 at 23:42 local time (Onshape's time stamp 2026-12-10T04:42:26Z): the
  assembly only ([cad/2026-12-09__Mag_pump_assembly.step](../cad/2026-12-09__Mag_pump_assembly.step)), received
  2026-12-10. The team's first revision of the design locked on 2026-12-08 ([D45](decisions.md)). Measured by
  [calcs/cad_check.py](../calcs/cad_check.py); what changed from 2026-12-08 is in the
  [CAD check](functional-design.md#changes-since-the-2026-12-08-snapshot).
- *Mag_pump_assembly* and *Mag_pump_parts*, exported 2026-12-08 (Onshape's time stamps 2026-12-08T18:57:08Z and
  18:57:30Z): the assembly
  ([cad/2026-12-08__Mag_pump_assembly.step](../cad/2026-12-08__Mag_pump_assembly.step)) and a parts file with one
  of each part the team makes ([cad/2026-12-08__Mag_pump_parts.step](../cad/2026-12-08__Mag_pump_parts.step)), the
  snapshot the team locked ([D45](decisions.md)). Measured by [calcs/cad_check.py](../calcs/cad_check.py); its
  changes from 2026-12-03 and its parts-file comparison are in the git history of the
  [CAD check](functional-design.md#cad-check).
- *Mag_pump_assembly*, exported 2026-12-03 (Onshape's time stamp 2026-12-03T18:43:24Z): the assembly only
  ([cad/2026-12-03__Mag_pump_assembly.step](../cad/2026-12-03__Mag_pump_assembly.step)). Measured by
  [calcs/cad_check.py](../calcs/cad_check.py); its changes from 2026-11-19 are in the git history of the
  [CAD check](functional-design.md#cad-check).
- *Mag_pump_assembly*, exported 2026-11-19: the assembly
  ([cad/2026-11-19__Mag_pump_assembly.step](../cad/2026-11-19__Mag_pump_assembly.step)) and one STEP per part
  ([cad/2026-11-19__Mag_pump_assembly/](../cad/2026-11-19__Mag_pump_assembly/)). Measured by
  [calcs/cad_check.py](../calcs/cad_check.py) and written up in the [CAD check](functional-design.md#cad-check). It
  replaced an export from earlier the same day that had the same parts but was missing screws.

## Vendor CAD

Makers' models of purchased parts, kept as received in [cad/vendor/](../cad/vendor/).

- WEG 00236ET3E56C-S, the motor of [D35](decisions.md): STEP AP214 from WEG (SolidWorks 2021, internal name
  "56HC_3PH_TEFC_GP_13898", dated 2022-09-20), downloaded from AutomationDirect
  (<https://www.automationdirect.com/pn/00236ET3E56C-S>) on 2026-12-01
  ([cad/vendor/00236ET3E56C-S.STEP](../cad/vendor/00236ET3E56C-S.STEP)). One part of 14 solids; the fan cover solid
  is invalid. Its size matches AutomationDirect's 2D drawing of the part
  (<https://cdn.automationdirect.com/static/drawings/2d/00236ET3E56C-S.pdf>, 2022-12-13): 13.90 in long, 7.33 in
  high, 56HC frame with C-face and feet. Placed on the team's adapter by
  [cad/models/weg_motor.py](../cad/models/weg_motor.py), which [cad/models/motor_fit.py](../cad/models/motor_fit.py)
  ([motor fit](functional-design.md#fit-on-the-teams-adapter)) and
  [cad/models/pump_running.py](../cad/models/pump_running.py) ([running motion](functional-design.md#running-motion))
  both use.

## To consult

- Ashby, M. F. *Materials Selection in Mechanical Design*. Butterworth-Heinemann. The selection method (translate,
  screen, rank, supporting information) and the performance indices in [materials.md](materials.md#selection-method).
- Budynas, R. G., Nisbett, J. K. *Shigley's Mechanical Engineering Design*. McGraw-Hill. Fatigue: endurance limit
  estimates, Marin correction factors, notch sensitivity. Needed for the infinite-life design in
  [functional-design.md](functional-design.md#fatigue).
- NSWC-11, *Handbook of Reliability Prediction Procedures for Mechanical Equipment*. Naval Surface Warfare Center.
  Component failure-rate models for the MTBF prediction ([D12](decisions.md)). Overview:
  <https://reliabilityeducation.com/intro-nswc.html>
- ISO 281, *Rolling bearings: Dynamic load ratings and rating life*. Defines L10.
- The "SKF blue book", named in the team's class notes ([team notes](#received-2026-12-03)): an SKF bearing
  catalogue. Which book and edition is to check. For bearing misalignment limits and axial location (fixed and
  floating bearings).
- Standards and specs named in the team's notes and tracker ([team notes](#received-2026-12-03)), none checked
  yet: ASME Y14.5-2018 (dimensioning and tolerancing, the team's drawing standard); EN 1563 (ductile iron,
  EN-GJS-350-22-LT); ASTM A48 (gray iron, Class 40) and Dura-Bar G2 (continuous-cast gray iron bar); ASTM A536
  (ductile iron, no low-temperature impact grade); AMS 2759/6 (gas nitriding, rotor); SAE J1926-1 (straight-thread
  O-ring ports); AS568 (O-ring sizes); Parker O-Ring Handbook ORD 5700 (groove sizes); UL 207 (refrigerant-containing
  components, strength test).
- API Standard 610, *Centrifugal Pumps for Petroleum, Petrochemical and Natural Gas Industries*. Minimum bearing L10
  of 25,000 h at rated conditions and 16,000 h at maximum loads. Taken from secondary sources so far (e.g.
  <https://www.reliableplant.com/Articles/Print/22602>); check the standard text.
- Guiding values of basic bearing life: pumps in permanent operation 40,000–60,000 h
  (<https://help.autodesk.com/cloudhelp/2026/ENU/Inventor-Help/files/GUID-D48016B4-90DC-42B2-8D0E-5DA01A36713A.htm>).
  Engineers Edge lists 50,000–60,000 h for machinery in continuous 24-hour service
  (<https://engineersedge.com/bearing/typical_bearing_life_14624.htm>). Bearing makers' catalogues are the primary
  source.
- ANSI/ASHRAE Standard 15 (Safety Standard for Refrigeration Systems) and Standard 34 (refrigerant designations and
  safety classification).
- UL 60335-2-34 (hermetic and semi-hermetic motor-compressors): probably no longer applies now that the motor is
  outside ([D33](decisions.md)); confirm.
- Hydraulic Institute, Europump, US DOE. *Pump Life Cycle Costs: A Guide to LCC Analysis for Pumping Systems*.
  Framework for the repair-vs-swap decision in [serviceability.md](serviceability.md).
- US EPA, Clean Air Act Section 608: refrigerant recovery and the prohibition on venting.
- Eaton Vickers and Denison vane pump service literature: replacement cartridge kits as a model for the field repair
  kit.
- An elastomer compatibility chart (e.g. Parker O-Ring Handbook) for R-134a and POE oil.
- A hydraulics text giving the vane pump displacement form V = 2eL(πD − zt), to confirm the derivation.
- Manufacturer literature for canned-motor refrigerant pumps and for thin-fluid rotary vane pumps (analogs).
- Magnetic-drive pump and coupling literature: breakaway torque sizing, containment can eddy losses, magnet
  temperature limits ([D33](decisions.md), [Q28](open-questions.md)).
- Relief valve practice for positive-displacement pumps and hydrostatic (trapped-liquid) relief in refrigerant
  systems ([Q27](open-questions.md)).
- Archard, J. F. (1953). Contact and rubbing of flat surfaces. *Journal of Applied Physics*, 24(8), 981–988. The
  wear law behind the vane tip wear budget ([functional-design.md](functional-design.md#vane-tip-wear)).
