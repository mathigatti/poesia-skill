import sys; sys.path.insert(0, __file__.rsplit("/", 2)[0])
from metrica import *
S = {"poeta":"po-e-ta","murciélago":"mur-cié-la-go","guitarra":"gi-ta-rra","pingüino":"pin-gwi-no","abstracto":"abs-trac-to","río":"rí-o",
"construcción":"cons-truc-ción","huevo":"hue-vo","ahora":"a-ho-ra","Uruguay":"u-ru-guai","leer":"le-er","ruido":"rui-do","prohibir":"prohi-bir","búho":"bú-ho","instante":"ins-tan-te","ciudad":"ciu-dad","buey":"buei","estoy":"es-toi","oír":"o-ír","ayer":"a-yer","querría":"que-rrí-a","atlas":"a-tlas"}
T = {"poeta":1,"ciudad":1,"Uruguay":2,"estoy":1,"canción":1,"árbol":0,"examen":1,"reloj":1,"ayer":1,"feliz":1}
V = {"Cultivo una rosa blanca":8,"en julio como en enero":8,"Mi verso es como un puñal":8,"negras vïolas, blancos alhelíes":11,
"son en mi camino focos de una luz enigmática":15,"Puedo escribir los versos más tristes esta noche":14,"Todo pasa y todo queda":8,"caminos sobre la mar":8,"Esta noche ha pasado Santiago":10,
"En un lugar de la Mancha":8,"Verde que te quiero verde":8,"que en el vidrio hay un goteo":8,"que hay en el charco":5,"Caminante, no hay camino":8,"Volverán las oscuras golondrinas":11,"y el límpido y noble marfil de tu testa socrática":15}
R = [("vaca","saca",1,1),("cielo","sereno",0,1),("caza","casa",1,1),("calle","valle",1,1),("cuento","siento",1,1),("luna","fortuna",1,1),("amor","flor",1,1),("sigue","persigue",1,1),
("mágico","trágico",1,1),("lluvia","rubia",1,1),("gracia","casa",0,1),("reina","pena",0,1),("guía","día",1,1),("coraje","ultraje",1,1),("gente","mente",1,1),("rey","ley",1,1),("bosque","noche",0,1),("dios","voz",1,1),("río","mío",1,1),("miedo","quedo",1,1),("aire","baile",0,1),("agua","fragua",1,1),("mes","después",1,1),("saque","ataque",1,1),("hoy","voy",1,1),("sangre","madre",0,1),("pájaro","árbol",0,1),("frágil","débil",0,0)]
mal=0
for w,e in S.items():
    r="-".join(silabas(w)[0]); 
    if r.replace("q","qu")!=e and r!=e: print("SIL",w,r,e); mal+=1
for w,e in T.items():
    if silabas(w)[1]!=e: print("TON",w,silabas(w)); mal+=1
for v,e in V.items():
    if contar(v)!=e: print("VERSO",v,analizar(v),e); mal+=1
for a,b,c,d in R:
    if (riman(a,b),riman(a,b,"asonante"))!=(c,d): print("RIMA",a,b,rima(a),rima(b)); mal+=1
print("fallas:",mal,"de",len(S)+len(T)+len(V)+len(R))
