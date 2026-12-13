"""Exercise every pair of discrete creator values through save validation and instance upload.

Run DC_QA_BROWSER=/usr/bin/chromium python3 tests/player_look_palette.py.
The companion player_identity_browser.py covers full frame rendering and slot UI.
"""
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path

from playwright.sync_api import sync_playwright

from native_support import game_origin
from player_identity_browser import FRAME, boot
from qa_support import launch_options

ROOT = Path(__file__).resolve().parents[1]
LEVELS = dict(hairStyle=11, skin=8, coat=7, hair=6, pants=4, eyes=4, outfit=2, browMatch=2)


def profiles():
    # Distinct slopes modulo the prime 11 cover all pairs before reducing to each palette.
    rows = []
    for i, j in product(range(11), repeat=2):
        row = {key: ((i + slope*j) % 11) % count for slope, (key, count) in enumerate(LEVELS.items())}
        row['browMatch'] = bool(row['browMatch'])
        rows.append(row)
    for a, b in combinations(LEVELS, 2):
        assert len({(row[a], row[b]) for row in rows}) == LEVELS[a]*LEVELS[b], (a, b)
    return rows


APPLY = """look => {
  const a=DC_APP, preview=a.creator.preview, store=a.getStore();
  for(const key of ['skin','hair','coat','pants','eyes']){
    const swatch=document.querySelector('[data-key="'+key+'"][data-value="'+look[key]+'"]');
    swatch.click();
    if(swatch.getAttribute('aria-pressed')!=='true')throw Error('Unselected '+key);
  }
  for(const [key,id] of [['hairStyle','characterHairStyle'],['outfit','characterOutfit']]){
    const select=document.getElementById(id);
    select.value=look[key];
    select.dispatchEvent(new Event('change',{bubbles:true}));
  }
  const brow=document.getElementById('characterBrowMatch');
  if(brow.checked!==look.browMatch)brow.click();
  // Use a real game snapshot, not the studio's intentionally empty world.
  const data=a.sim.serialize(), slot=store.active();
  data.identity=preview.serialize().identity;
  if(slot)store.update(slot.id,data,slot.revision);
  else store.create('Paleta',data);
  return store.active().data.identity;
}"""


def main():
    rows = profiles()
    raw = (ROOT/'index.html').read_bytes()
    digest = sha256(raw).hexdigest()
    errors, external = [], []
    # Reuse the production buffer reader. Upload each preview without rasterizing
    # the scene 121 times or replacing renderer methods on the game page.
    step = 'a.loop(performance.now());'
    assert FRAME.count(step) == 1
    read_buffers = FRAME.replace(step, 'r.updateDynamic(a.creator.preview);')
    with game_origin(ROOT) as origin, sync_playwright() as pw:
        browser = pw.chromium.launch(**launch_options())
        context = browser.new_context(reduced_motion='reduce')
        page = boot(context, origin, len(raw), digest, errors, external)
        page.click('#freeRoam')
        initial = page.evaluate('DC_APP.creator.preview.serialize().identity')
        for row in rows:
            expected = {**initial['look'], **row}
            saved = page.evaluate(APPLY, row)
            assert saved == {**initial, 'look': expected}, (row, saved)
            result = page.evaluate(read_buffers)
            assert result['look'] == expected and result['current'] and result['studio'], result
            assert result['morphs'] and result['outfitLoaded'] and result['gl'] == 0, result
            assert result['checked'] == result['expected'] and not result['bad'], result
            assert result['garments'] == result['expectedGarments'], result
            prefix = f'groom_{row["hairStyle"]}_0_'
            assert bool(result['grooms']) == (row['hairStyle'] != 3), result
            assert all(k.startswith(prefix) for k in result['grooms']), result
        assert page.evaluate('DC_APP.getStore().active().revision') == len(rows)
        assert not errors and not external, (errors, external)
        browser.close()
    pairs = sum(a*b for a, b in combinations(LEVELS.values(), 2))
    print(f'{len(rows)} creator profiles, {pairs} value pairs, HTML {digest}')


if __name__ == '__main__':
    main()
