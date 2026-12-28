"""Japanese trees for the town, modelled on how each species really grows (see the overnight build plan):

pine     black pine (kuromatsu): dark crooked trunk that leans, branches held out flat, needles in separate flat cloud pads
sugi     Japanese cedar: very tall straight red-brown trunk, bare below, narrow lumpy cone of dark blue-green clumps
sakura   cherry: short dark trunk splitting low into wide limbs, a broad flat umbrella of pale pink blossom
keyaki   zelkova: the big shade tree of shrines and crossings, a vase of upswept limbs under a wide rounded crown
maple    momiji: slender, several stems, layered sprays of small red leaves
bamboo   a clump of tall thin green culms that bow outward, leaf sprays in the top third
ume      plum: small gnarled tree with white blossom dots (back gardens)

The drawing itself is in blender/foliage.py. Built once into the town's model library and instanced.
"""
import foliage
from foliage import KINDS

# library names: the town already uses pine_0.., sugi_0.., sakura_0.., maple_0.., leaf_0.. (leaf = keyaki now)
TREES = {f'{k}_{i}': (k, s) for k, s, n in [('pine', 1.0, 4), ('maple', 1.15, 2), ('sakura', 1.0, 3), ('sugi', 1.0, 3), ('keyaki', 0.9, 2), ('bamboo', 1.0, 2), ('ume', 1.4, 2)] for i in range(n)}
ALIAS = {'leaf_0': 'keyaki_0', 'leaf_1': 'keyaki_1', 'leaf_2': 'keyaki_0'}

def build(kind, s=1.0, seed=0):
    KINDS[kind](s, seed)

def at(x, y, s=1.0, kind='pine', seed=0, z=0.0, **_):
    """Build a tree standing at (x, y, z) (drop-in for inklib.tree inside the town's models)."""
    return foliage.at(x, y, s, kind, seed, 0.0, z)
