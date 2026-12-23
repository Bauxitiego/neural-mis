# Verification of the QOBLIB data

14 August 2026. Script: `scripts/verify_data.py`

All the results of this project are compared with the solutions of QOBLIB. For this reason, the solutions were verified first. For each
graph, the script confirms that no two nodes of the solution are connected, and that the size of the set is equal to the value given in
the file.

## Results

The 50 solutions are valid independent sets. Of these, 38 are proven to be optimal and 12 are the best known. The graphs have between 17
nodes (farm) and 4,000 nodes (C4000-5).

Some of the best known solutions contain only the list of nodes and do not give the size of the set. In those cases the script reports the
size as `n/a`, and only the independence of the nodes was verified.

## Error during the download

Nine graph files, including `C4000-5.gph`, were empty after the first download. The Contents API of GitHub does not return files larger than
about 1 MB, and it does not give an error. The files were downloaded again from `raw.githubusercontent.com`, using the same commit.
