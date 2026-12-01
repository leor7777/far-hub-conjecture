# The Far-Hub Conjecture is false: a counterexample to Graffiti.pc Conjecture 352

"Far-Hub Conjecture" is our informal nickname for **Graffiti.pc Conjecture 352**. That conjecture is a lower bound on the total domination number of a tree, from Ermelinda DeLaViña's list *Written on the Wall II: Conjectures of Graffiti.pc*. It was generated in 2009 and was still marked open in the list's latest archived copy (July 2026).

**This repository gives an 18-vertex tree that breaks it.** The same search also breaks the related **Conjectures 358 and 359**.

![The 18-vertex counterexample tree](tree.svg)

## In one paragraph

Place guards on some vertices of a tree so that every vertex, including each guard, is next to a guard. The fewest guards that work is the **total domination number** γₜ. Conjecture 352 says you always need at least

> (number of groups formed by the degree-2 vertices and their neighbours) + ⌈½ × how far the busiest vertex is from the rest of the tree⌉

guards. In the tree above that formula gives 2 + ⌈11/2⌉ = **8**, but the 7 teal guards already cover every vertex. So the conjecture is false.

It fails because putting the busiest vertex (the "hub", vertex 5) at the far end of a long path makes the formula large. A path is cheap to guard, though: two side-by-side guards cover about four vertices along it.

## The precise statements

Source: E. DeLaViña, *Written on the Wall II*, conjectures 352, 358 and 359, generated Feb. 18, 2009 (cms.dt.uh.edu/faculty/delavinae/research/wowII). Each applies to every tree T on n > 2 vertices.

| # | Conjectured lower bound on γₜ(T) | Counterexample | γₜ | Bound |
|---|---|---|---|---|
| **352** | c(⟨N(D₂) ∪ D₂⟩) + ⌈½·ecc_avg(M)⌉ | 18 vertices | **7** | **8** |
| **358** | ½·ecc(C) + number of isolated vertices of ⟨S(T)⟩ | 19 vertices | **9** | **9.5** |
| **359** | ½·ecc(C) + c(⟨S(T) ∪ L⟩) | same 19 vertices | **9** | **9.5** |

Notation:
- D₂ is the set of degree-2 vertices, and N(·) is the open neighbourhood of a set.
- c(⟨X⟩) is the number of components of the subgraph induced by X.
- M is the set of maximum-degree vertices, and ecc_avg(M) is their mean eccentricity.
- C is the center, and ecc(C) is the largest distance from any vertex to C.
- S(T) is the set of support vertices, and L is the set of leaves.

**Edge lists:**
- The tree for #352 has edges 0-1, 1-2, 2-3, 3-4, 4-5, 5-6, 5-7, 5-8, 1-9, 0-10, 10-11, 11-12, 12-13, 13-14, 14-15, 10-16, 0-17. A total dominating set of size 7 is {0, 1, 4, 5, 10, 13, 14}.
- The tree for #358 and #359 has edges 0-1, 1-2, 2-3, 3-4, 4-5, 5-6, 6-7, 4-8, 1-9, 0-10, 10-11, 11-12, 12-13, 13-14, 14-15, 15-16, 13-17, 10-18.

## Verify it yourself

```
python3 verify.py
```

The script uses only the Python standard library, finds γₜ by trying every subset, and recomputes every term of each bound. It runs in under a second.

## How the counterexamples were found and checked

- **Smallest counterexamples.** nauty's `gentreeg` listed every tree on 3–19 vertices, and the code in `search/` tested each one. Neither conjecture fails on 17 or fewer vertices. The #352 tree is the only 18-vertex counterexample. The #358/#359 tree is the only counterexample with at most 19 vertices.
- **Larger cases.** Simulated annealing (`search/anneal.py`) found more counterexamples to #352 on 24, 36 and 50 vertices.
- **No reading ambiguity.** The #352 tree has a single maximum-degree vertex and the #358 tree has a single center, so the terms that could be read more than one way take the same value under every reading.
- **Prior work.** As of 2026-11-30 we found no paper or web page resolving these conjectures. *Graffiti.pc on the total domination number of a tree* (DeLaViña, Larson, Pepper, Waller) resolves the neighbouring conjectures 331, 355, 357 and 368 but does not address these.

## Credits and caveats

The counterexamples were found with AI-assisted computer search and checked by brute force. This work has not been peer-reviewed. The original conjecture list is offline, so it may have been updated after its July 2026 archived copy.

Keywords: Far-Hub Conjecture, Graffiti.pc conjecture 352, Graffiti.pc 358, Graffiti.pc 359, Written on the Wall II, total domination number of a tree, counterexample, automated conjecturing, DeLaViña.
