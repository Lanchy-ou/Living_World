import * as THREE from "three";

/** The map sees layer zero. The sun also sees the separate caster lists. */
export const CASTERS = 1;

/**
 * One geometry and finish in one pass. Three r187 calls intersectsFrustum before
 * uploading instance data in both the map and PCF shadow passes. Keep a separate
 * list in each pass so a tree outside the picture can still shadow the ground.
 */
class PropDraw extends THREE.InstancedMesh {
  private members: THREE.Mesh[] = [];
  private selected: THREE.Mesh[] = [];

  setMembers(members: THREE.Mesh[]) {
    this.members = members;
    // A retained source can have moved, including through a parent transform.
    this.selected.length = 0;
  }

  override intersectsFrustum(frustum: Parameters<THREE.Mesh["intersectsFrustum"]>[0]) {
    let count = 0, changed = false;
    for (const mesh of this.members) {
      if (!mesh.intersectsFrustum(frustum)) continue;
      if (this.selected[count] !== mesh) {
        this.setMatrixAt(count, mesh.matrixWorld);
        this.selected[count] = mesh;
        changed = true;
      }
      count++;
    }
    if (changed) this.instanceMatrix.needsUpdate = true;
    if (changed || count !== this.count) this.boundingSphere = null;
    this.selected.length = this.count = count;
    return count > 0;
  }
}

/**
 * Place Watch's opaque, shadow-casting props in source. Keep the original
 * hierarchy for stock, LOD and placement. Only the instance draws join the
 * scene when enabled. The sources and output share the stage's world axes.
 */
export function makePropBatches(root: THREE.Group, enabled: boolean) {
  const source = enabled ? new THREE.Group() : root;
  type Pair = { colour: PropDraw; shadow: PropDraw };
  const pairs = new Map<string, Pair>();

  function release(pair: Pair) {
    for (const draw of [pair.colour, pair.shadow]) {
      draw.removeFromParent();
      draw.dispose();
    }
  }

  function sync() {
    if (!enabled) return;
    source.updateMatrixWorld(true);
    const groups = new Map<string, THREE.Mesh[]>();
    source.traverseVisible(mesh => {
      if (!(mesh instanceof THREE.Mesh)) return;
      // A stop chooses a geometry before grouping. Different finishes on a
      // shared sculpt (for example lit clay) must stay separate.
      const key = mesh.geometry.uuid + ":" + [mesh.material].flat().map(m => m.uuid).join();
      const group = groups.get(key);
      if (group) group.push(mesh);
      else groups.set(key, [mesh]);
    });

    for (const [key, pair] of pairs) {
      const members = groups.get(key);
      if (!members || members.length > pair.colour.instanceMatrix.count) {
        release(pair);
        pairs.delete(key);
      }
    }
    for (const [key, members] of groups) {
      let pair = pairs.get(key);
      if (!pair) {
        const { geometry, material } = members[0];
        const colour = new PropDraw(geometry, material, members.length);
        colour.receiveShadow = true;
        const shadow = new PropDraw(geometry, material, members.length);
        shadow.layers.set(CASTERS);
        shadow.castShadow = true;
        root.add(colour, shadow);
        pair = { colour, shadow };
        pairs.set(key, pair);
      }
      pair.colour.setMembers(members);
      pair.shadow.setMembers(members);
    }
  }

  return { source, sync, dispose() { pairs.forEach(release); pairs.clear(); } };
}
