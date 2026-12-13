import sys,bpy,json
from pathlib import Path
R=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(Path.home()/'.agents/skills/blender-asset-qa/scripts'))
import qa_check
unique={}
for o in bpy.context.scene.objects:
 if o.type=='MESH' and not o.name.startswith('Bloom'):unique[o.data]=o.name
for label,names in [('all',list(unique.values())),('hinge',[o.name for o in bpy.context.scene.objects if o.name.startswith('Left_Upper')]),('viola',['Viola0_Viola'])]:
 result=qa_check.run(objects=names,profile='render',eps=.0002)
 (R/'review/logs'/('qa-'+label+'.json')).write_text(json.dumps(result,indent=1))
 print('QA',label,result['pass'],len(result['warnings']),str(result['errors'])[:550])
