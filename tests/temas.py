import random
COSA = ["una heladera vieja", "un perro callejero", "la abuela", "un robot de cocina", "el último tren", "una bicicleta oxidada", "un pulpo", "la cola del banco", "una guitarra sin cuerdas", "un volcán", "el vecino del quinto", "una carta sin abrir", "un astronauta", "la lluvia", "un ajedrecista", "el pan recién hecho"]
SIT = ["que extraña el mar", "en pleno invierno", "que no puede dormir", "durante un apagón", "el día después de la fiesta", "que guarda un secreto", "a punto de rendirse", "en la frontera", "vista desde un balcón", "que aprende a reírse"]
def temas(n, seed=7):
    r = random.Random(seed); t = [f"{a} {b}" for a in COSA for b in SIT]; return r.sample(t, n)
