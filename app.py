from flask import Flask, render_template, request, redirect, session, url_for, jsonify
from datetime import datetime
import os

from db import SessionLocal, engine
from models.models import Base, Region, Comuna, AvisoAdopcion, Foto, ContactarPor
from sqlalchemy.orm import joinedload

app = Flask(__name__)

# Configuración para subir imágenes
UPLOAD_FOLDER = os.path.join("static", "img")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

#rutas principales
#Portada, debe mostrar los ultimos 5 avisos de adopción ingresados
@app.route('/')
def portada():
    with SessionLocal() as session:
        ultimos_avisos = session.query(AvisoAdopcion)\
            .options(
                joinedload(AvisoAdopcion.comuna),
                joinedload(AvisoAdopcion.fotos)
            )\
            .order_by(AvisoAdopcion.fecha_ingreso.desc())\
            .limit(5)\
            .all()
        return render_template('index.html', avisos=ultimos_avisos)

# Agregar aviso de adopción, debe permitir subir varias fotos y seleccionar multiples formas de contacto
@app.route('/agregar', methods=['GET', 'POST'])
def agregar():
    session = SessionLocal()
    regiones = session.query(Region).all()
    #Guardar aviso con fecha
    if request.method == 'POST':
        data = request.form
        fecha_entrega = datetime.strptime(
            data.get('fecha-entrega'), '%Y-%m-%dT%H:%M'
        ) if data.get('fecha-entrega') else None

        #Crear nuevo aviso
        nuevo_aviso = AvisoAdopcion(
            fecha_ingreso=datetime.now(),
            comuna_id=int(data.get('seleccion-comuna')),
            sector=data.get('sector'),
            nombre=data.get('nombre'),
            email=data.get('email'),
            celular=data.get('phone'),
            tipo=data.get('tipo-mascota'),
            cantidad=int(data.get('cantidad-mascotas')),
            edad=int(data.get('edad-mascotas')),
            unidad_medida='a' if data.get('formato-edad') == 'años' else 'm',
            fecha_entrega=fecha_entrega,
            descripcion=data.get('descripcion')
        )
        #Guardar el ID del aviso
        session.add(nuevo_aviso)
        session.commit()  

        #guardar fotos
        fotos = request.files.getlist("foto")
        for archivo in fotos:
            if archivo and archivo.filename:
                ruta_completa = os.path.join(app.config["UPLOAD_FOLDER"], archivo.filename)
                archivo.save(ruta_completa)
                nueva_foto = Foto(
                    ruta_archivo="img/" + archivo.filename,
                    nombre_archivo=archivo.filename,
                    aviso_id=nuevo_aviso.id
                )
                session.add(nueva_foto)

        #Guardar formas de contactop
        contactos_seleccionados = request.form.getlist("contacto")
        for contacto in contactos_seleccionados:
            id_value = data.get(f"ID_{contacto}")  # ej: ID_whatsapp
            if id_value:
                nuevo_contacto = ContactarPor(
                    nombre=contacto,
                    identificador=id_value,
                    aviso_id=nuevo_aviso.id
                )
                session.add(nuevo_contacto)

        session.commit()
        session.close()

        return {"success": True, "message": "Aviso agregado correctamente"}

    session.close()
    return render_template('agregar.html', regiones=regiones)

#Ruta de listado de avisos con paginación
@app.route('/listado')
def listado():
    page = request.args.get('page', 1, type=int)
    per_page = 5

    with SessionLocal() as session:
        total_avisos = session.query(AvisoAdopcion).count()
        total_pages = (total_avisos + per_page - 1) // per_page

        avisos = (session.query(AvisoAdopcion)
                  .options(joinedload(AvisoAdopcion.comuna),
                           joinedload(AvisoAdopcion.fotos))
                  .order_by(AvisoAdopcion.fecha_ingreso.desc())
                  .offset((page - 1) * per_page)
                  .limit(per_page)
                  .all())

        return render_template('listado.html', avisos=avisos, page=page, total_pages=total_pages)

#Ruta para la informacion del aviso, tiene que tener la información del aviso (rellenado en el form)
@app.route('/info/<int:id>')
def infoadop(id):
    with SessionLocal() as session:
        aviso = (
            session.query(AvisoAdopcion)
            .join(Comuna)
            .join(Region)
            .options(
                joinedload(AvisoAdopcion.comuna).joinedload(Comuna.region),
                joinedload(AvisoAdopcion.fotos),
                joinedload(AvisoAdopcion.contactos)
            )
            .filter(AvisoAdopcion.id == id)
            .first()
        )

        if not aviso:
            return "Aviso no encontrado", 404

        return render_template('infoadop.html', aviso=aviso)

#Ruta que ayuda a obtener las comunas de una región específica
@app.route('/api/comunas/<int:region_id>')
def obtener_comunas(region_id):
    with SessionLocal() as session:
        comunas = session.query(Comuna).filter_by(region_id=region_id).all()
        return jsonify([{"id": c.id, "nombre": c.nombre} for c in comunas])

#Ruta para que aparezcan las estadistica, pero estas no funcionan dinamicamente    
@app.route('/estadisticas')
def estadisticas():
    return render_template('estadisticas.html')

if __name__ == '__main__':
    app.run(debug=True)
