# Mathematical foundation

## Pixel baseline
For aligned RGB arrays A and B, define d(x,y) = max_c |A(x,y,c)-B(x,y,c)|. Mark a pixel if d > t (default t=24 on the 0–255 scale). The changed fraction is the number of marked pixels divided by H*W. Four-connected components give bounding boxes after a minimum area filter. This is sensitive to animation, antialiasing, translations and resolution differences. Mismatched sizes are rejected rather than silently resized.

## Geometry
For rectangles A and B, I = max(0,min(right_A,right_B)-max(left_A,left_B)) * max(0,min(bottom_A,bottom_B)-max(top_A,top_B)).
IoU = I / (area_A + area_B - I).
Peer overlap coefficient = I / min(area_A,area_B). Off-viewport fraction = 1 - intersection(element,viewport)/area_element.
The latter two scores are compared to 0.10. Only new or worsened violations are regressions (increase strictly greater than 0.05).

## Evidence fusion
A suspected defect requires a new/worsened geometric violation and a qualifying changed region intersecting one of its boxes. This is corroboration, not causal attribution. Changes without corroboration trigger review, not automatic acceptance. A no-detected-regression result does not certify correctness.

## Assumptions and future work
Stable viewport, DPR=1, aligned screenshots, stable element IDs, visible peers grouped explicitly, no intentional overlap unless declared. A scrolling page requires viewport-aware policies. Geometry is not sufficient for text clipping, contrast, missing images or accessibility compliance. No probability calibration or learned model exists yet.

Future temporal rule: require k out of n observations before escalating; compare event-level false alerts and detection delay. Future learned model: train on independent template groups and calibrate on validation only. Evaluate selective risk = errors among non-abstained predictions / non-abstained predictions, and coverage = non-abstained / total. Report both; abstaining on everything is not success.

## Reliability hardening
The Python and static browser triage engines now review empty geometry, changes in element identity or inspection policy (peer group or overlap exemption), and any above-threshold pixel change even when it is too small to form a qualifying region. These are conservative implementation changes, not a new statistical guarantee. They may increase human review burden. The earlier published experiments remain tied to their original commits. Cross-runtime parity is tested on deterministic fixtures, not proven for all inputs.
