from pathlib import Path
for mod in ['base','wings','palace','supports','gardens','land','flowers','embellish']:
 exec(compile(Path(__file__).with_name(mod+'.py').read_text(encoding='utf-8-sig'),mod+'.py','exec'))
init();materials();wings()
if '--iris' in sys.argv:save('Iris')
else:
 palace();support();landscaping();landscape();enrich();roots();arbor();lace();botanical();insects()
 bpy.data.texts.new('Garden.json').write(json.dumps(dict(lamps=lights,paths=route,falls=falls,period=2.75)))
 save('Pavilion')

