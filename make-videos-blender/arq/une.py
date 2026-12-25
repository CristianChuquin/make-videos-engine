"""une.py <voz> <salida.mp4> <seg1.mp4> <seg2.mp4> … — une las escenas en orden, pone la voz sin recomprimir el video y comprueba"""
import sys,subprocess as S,os,re
voz,out,seg=sys.argv[1],sys.argv[2],sys.argv[3:]; L=out+'.lista'; open(L,'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in seg))
S.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',L,'-i',voz,'-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True); os.remove(L)
d=lambda s:float(S.run(['ffprobe','-v','error','-select_streams',s,'-show_entries','stream=duration','-of','csv=p=0',out],capture_output=True,text=True).stdout.split()[0]); v,a=d('v'),d('a'); e=S.run(['ffmpeg','-v','error','-i',out,'-f','null','-'],capture_output=True,text=True).stderr; n=len(re.findall('silence_start',S.run(['ffmpeg','-hide_banner','-i',out,'-af','silencedetect=n=-45dB:d=1','-f','null','-'],capture_output=True,text=True).stderr))
print(f'video {v:.2f} s · voz {a:.2f} s · diferencia {v-a:+.2f} · silencios >1 s: {n} · {os.path.getsize(out)/1e6:.0f} MB · decodifica {"sin errores" if not e.strip() else "CON ERRORES"}'); sys.exit(abs(v-a)>.15 or bool(e.strip()))
