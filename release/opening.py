"""Show the measured comparison and direct access to the saved cases."""
from pathlib import Path

page = Path("website/dist/index.html")
html = page.read_text()
evidence = Path("FINDINGS.md").read_text()
assert all(value in evidence for value in ('28 of 64', '64 of 64', '1.89'))
start = html.index('          <p class="lede">')
end = html.index('        </div>\n        <aside class="saved"', start)
background = html[start:end]
old_action = '          <p><a class="button primary" href="#desk">Open the query desk</a></p>\n'
assert background.count(old_action) == 1
opening = '''          <p class="opening-result">In our Python rebuild, incremental search missed valid cost–latency plans on <strong>28 of 64 synthetic queries</strong> when write cost depended on worker size. Tracking worker size during pruning recovered the full frontier on <strong>all 64</strong>, with a larger set of plans to keep.</p>
          <p><a class="button primary" href="#desk">Compare saved query plans</a></p>
          <details>
            <summary>How we rebuilt the search and tested the separable control</summary>
'''
opening += background.replace(old_action, "", 1) + "          </details>\n"
html = html[:start] + opening + html[end:]
target = 'id="desk"'
assert html.count(target) == 1
target_at = html.index(target)
tag = html[html.rfind("<", 0, target_at):html.index(">", target_at)]
if 'tabindex="-1"' not in tag:
    html = html.replace(target, target + ' tabindex="-1"', 1)
page.write_text(html)
