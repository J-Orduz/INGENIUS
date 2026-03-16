import asyncio
from pyppeteer import launch
from pyppeteer.errors import PageError, NetworkError
import pandas as pd
import xlsxwriter
from unidecode import unidecode as unidecode
import openpyxl as op
import numpy as np
import os
import sys

#Bibliotecas de Mysql (comentadas por ahora)
# import mysql.connector

# Ruta del proyecto al PYTHONPATH
ruta_proyecto = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ruta_proyecto not in sys.path:
    sys.path.insert(0, ruta_proyecto)
# Obtener la ruta base del proyecto (Python-UIFI)
ruta_base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# Ruta a la carpeta de Excel_Generados
ruta_excel = os.path.join(ruta_base, "Excel_Generados")

# Crear la carpeta Excel_Generados si no existe
if not os.path.exists(ruta_excel):
    os.makedirs(ruta_excel)

# Ruta al archivo urls.txt (está en la misma carpeta que este script)
ruta_urls = os.path.join(os.path.dirname(os.path.abspath(__file__)), "urls.txt")

#Verificar que el archivo urls.txt existe
if not os.path.exists(ruta_urls):
    print(f"ERROR: No se encuentra el archivo {ruta_urls}")
    print("Asegúrate de que el archivo urls.txt está en la misma carpeta que este script")
    sys.exit(1)

#Se abre archivo .txt con las URL de los grupos de investigación
with open(ruta_urls, 'r', encoding='utf-8') as fh:
    urls = fh.readlines()
    urls = [url.strip() for url in urls if url.strip()]  # strip `\n` y eliminar líneas vacías

if not urls:
    print("ERROR: El archivo urls.txt está vacío")
    sys.exit(1)

print(f"Se encontraron {len(urls)} URLs para procesar")

#Función Guardar en Excel (versión sin formato condicional para evitar dependencias)
def Base_Excel(df, urlc, grupo, ruta):
    # Si hay carácteres que no se puedan pasar en excel se hace un try - catch
    try:
        # Crear nombre de archivo seguro (eliminar caracteres no permitidos)
        nombre_archivo = str(urlc) + '. ' + grupo + '.xlsx'
        # Reemplazar caracteres no permitidos en nombres de archivo
        nombre_archivo = nombre_archivo.replace('/', '-').replace('\\', '-').replace(':', '-').replace('*', '-').replace('?', '-').replace('"', '-').replace('<', '-').replace('>', '-').replace('|', '-')
        ruta_completa = os.path.join(ruta, nombre_archivo)
        
        # Verificar si el archivo existe para decidir el modo
        if os.path.exists(ruta_completa):
            # Si existe, abrir en modo append
            with pd.ExcelWriter(ruta_completa, engine="openpyxl", mode="a", if_sheet_exists='replace') as writer:
                #Se nombra cada hoja según el título de la tabla
                Hoja = str(df.iloc[0, 0]) if not df.empty else "Datos"
                Hoja = Hoja.replace('/', '-').replace('\\', '-').replace(':', '-').replace('*', '-').replace('?', '-').replace('"', '-').replace('<', '-').replace('>', '-').replace('|', '-')
                # Limitar el nombre de la hoja a 31 caracteres (límite de Excel)
                Hoja = Hoja[:31]
                
                # Guardar sin formato condicional para evitar dependencias
                df.to_excel(writer, sheet_name=Hoja, index=False, header=False)
        else:
            # Si no existe, crear nuevo archivo
            with pd.ExcelWriter(ruta_completa, engine="openpyxl") as writer:
                Hoja = str(df.iloc[0, 0]) if not df.empty else "Datos"
                Hoja = Hoja.replace('/', '-').replace('\\', '-').replace(':', '-').replace('*', '-').replace('?', '-').replace('"', '-').replace('<', '-').replace('>', '-').replace('|', '-')
                Hoja = Hoja[:31]
                df.to_excel(writer, sheet_name=Hoja, index=False, header=False)
            
    except Exception as e:
        print(f"Error guardando en Excel: {e}")

#Función para limpiar caracteres especiales
def limpiar_texto(texto):
    if not texto:
        return ""
    try:
        # Aplicar unidecode para eliminar acentos y caracteres especiales
        return unidecode(str(texto))
    except:
        return str(texto)

#Función principal
async def main():
    print("Iniciando navegador...")
    
    try:
        #Se abre el navegador (False: para no ver el proceso, True: para verlo)
        browser = await launch({
            'headless': True,  # True para no ver el proceso
            'executablePath': r'C:\Program Files\Google\Chrome\Application\chrome.exe',
            'args': [
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-dev-shm-usage',
                '--disable-gpu',
                '--disable-features=IsolateOrigins,site-per-process',
                '--window-size=1920,1080'
            ]
        })
    except Exception as e:
        print(f"Error al iniciar el navegador: {e}")
        print("Verifica que Chrome esté instalado en la ruta especificada")
        return

    page = await browser.newPage()
    # Establecemos un User-Agent para evitar bloqueos
    await page.setUserAgent(
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
    )
    # Aseguramos que la navegación espere lo suficiente para evitar problemas
    page.setDefaultNavigationTimeout(60_000)  # 60 segundos de espera por si tarda mucho la carga

    urlc = 1 #Contador de URL's
    for url in urls:
        try:
            print(f"\nProcesando URL {urlc} de {len(urls)}: {url}")
            await page.goto(url, {'waitUntil': 'networkidle0'})  # Esperar a que la red esté idle
            
            #Se extraen el nombre del grupo
            elemento_span = await page.querySelector('span')
            if elemento_span:
                grupo = await page.evaluate('(element) => element.textContent', elemento_span)
                grupo = grupo.replace(":", "").strip()
                grupo = limpiar_texto(grupo)  # Limpiar caracteres especiales
            else:
                grupo = f"Grupo_{urlc}"
                print(f"  No se encontró el nombre del grupo, usando: {grupo}")
            
            print(f"  Grupo: {grupo}")
            
            # Crear nombre de archivo seguro
            nombre_archivo = str(urlc) + '. ' + grupo + '.xlsx'
            nombre_archivo = nombre_archivo.replace('/', '-').replace('\\', '-').replace(':', '-').replace('*', '-').replace('?', '-').replace('"', '-').replace('<', '-').replace('>', '-').replace('|', '-')
            ruta_completa = os.path.join(ruta_excel, nombre_archivo)
            
            # Eliminar el archivo si existe para empezar desde cero
            if os.path.exists(ruta_completa):
                os.remove(ruta_completa)
            
            elements = await page.xpath('html/body/table')
            if not elements:
                print(f"  No se encontraron tablas en la página")
            
            elem = 1 #Contador de elementos
            bandera = 100
            
            for element in elements:
                #Se extraen los tr de las tablas como una lista
                tr = await page.evaluate(
                    '''(element) =>
                        [...element.children].map(child => child.textContent)''',
                    element)
                
                #Se toman aquellos que tengan una longitud mayor a 320
                if tr and len(tr[0]) > 320:
                    #Se quitan los saltos de línea y demás carácteres
                    re = tr[0].split("\n                ")
                    
                    #Se identifican los Chulos por medio de los caracteres repetidos
                    if len(re) > 0 and "Artículos publicados" in re[0]:
                        for i in range(len(re) - 2):
                            if i + 2 < len(re) and re[i] == re[i + 1] == re[i + 2]:
                                valor_reemplazo = "CHULO"
                                re[i:i + 3] = [valor_reemplazo]
                        bandera = elem
                    
                    if elem > bandera:
                        for i in range(len(re) - 1):
                            if i + 1 < len(re) and re[i] == re[i + 1]:
                                valor_reemplazo = "CHULO"
                                re[i:i + 1] = [valor_reemplazo]
                    
                    #Se reemplazan los saltos de línea y los carácteres no permitidos
                    re = [limpiar_texto(i) for i in re]
                    re = [i.replace("\n            \n            ", "") for i in re]
                    re = [i.replace("\n", " ") for i in re]
                    re = [i.replace('    ', " ") for i in re]
                    re = [i.replace('~', "") for i in re]
                    re = [i.replace('', "") for i in re]
                    re = [i.replace('', " ") for i in re]
                    re = [i.replace('', " ") for i in re]
                    re = [i.replace('', " ") for i in re]
                    
                    # Filtrar elementos vacíos y eliminar espacios extras
                    re = [i.strip() for i in re if i and i.strip()]
                    
                    if re:  # Solo procesar si hay datos
                        #Se pasa a un dataframe en pandas
                        df = pd.DataFrame(re)
                        #Se guarda la información en excel
                        Base_Excel(df, urlc, grupo, ruta_excel)
                    
                    elem = elem + 1 #Contador de elementos
            
            # Después de procesar todas las hojas del grupo, guardar en BD
            try:
                # En extractor.py, después de generar el Excel
                from database import mainBD
                print(f"  Guardando datos en base de datos...")
                mainBD.procesar_excel_completo(ruta_completa, urlc)
            except ImportError as e:
                print(f"  Error importando mainBD: {e}")
                print(f"  Asegúrate de que la estructura de carpetas sea correcta")
            except Exception as e:
                print(f"  Error guardando en BD: {e}")
                
            # Verificar que el archivo tenga al menos una hoja
            try:
                if os.path.exists(ruta_completa):
                    workbook1 = op.load_workbook(ruta_completa)
                    if len(workbook1.sheetnames) == 0:
                        # Si no hay hojas, crear una hoja por defecto
                        df_default = pd.DataFrame(["No se encontraron datos"])
                        with pd.ExcelWriter(ruta_completa, engine="openpyxl") as writer:
                            df_default.to_excel(writer, sheet_name="Datos", index=False, header=False)
                    else:
                        workbook1.save(ruta_completa)
            except Exception as e:
                print(f"  Error al verificar el archivo Excel: {e}")
            
            urlc = urlc + 1
            print(f"  Completado {urlc-1} de {len(urls)}")
            
        except Exception as e:
            print(f"  Error procesando URL {url}: {e}")
            urlc = urlc + 1
            continue
    
    await page.close()
    await browser.close()
    print("\n¡Proceso completado!")

#Punto de entrada principal
if __name__ == "__main__":
    print("Iniciando proceso de extracción...")
    print(f"Los archivos Excel se guardarán en: {ruta_excel}")
    
    # Crear un nuevo event loop
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(main())
    except KeyboardInterrupt:
        print("\nProceso interrumpido por el usuario")
    except Exception as e:
        print(f"\nError durante la ejecución: {e}")
    finally:
        # Cerrar el loop
        try:
            loop.close()
        except:
            pass