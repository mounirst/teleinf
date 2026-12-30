#!/home/pi/tic/venv/bin/python
import serial
import time
import configparser
import datetime
import psycopg2

# Par defaut
debug=True
max_index = 100000
max_trame = 30

# Charger la configuration
config = configparser.ConfigParser()
config.read('/home/pi/tic/config.ini')

# Parametres generaux
config.getboolean('general', 'debug')

# Paramètres de la base de données
db_config = {
    'dbname': config['postgresql']['dbname'],
    'user': config['postgresql']['user'],
    'password': config['postgresql']['password'],
    'host': config['postgresql']['host'],
    'port': config['postgresql']['port']
}

# max_index = int(
# max_trame = int(

# Demarrage
print("Debug: ", debug)

cles_connues = ["ADCO", "OPTARIF", "ISOUSC", "HCHC", "HCHP", "PTEC", "IINST", "IMAX", "PAPP", "HHPHC", "MOTDETAT"]

try:
    conn = psycopg2.connect(**db_config)
except Exception as e:
    print(f"Erreur lors de l'insertion des données : {e}")
    exit(-1)

terminal = serial.Serial(port='/dev/serial0', baudrate=1200,
                         bytesize=serial.SEVENBITS,
                         parity=serial.PARITY_EVEN,
                         stopbits=serial.STOPBITS_ONE)

tramevalide = False
index = 0
compteur_variable = 0
compteur_trame = 0

try:

    while index < max_index:
        ligne = terminal.readline().decode('ascii', errors='ignore').rstrip()
        champs = ligne.split()
        cle = champs[0]
        if cle in cles_connues:
            value = champs[1]
            if debug: print("Cle: ", cle, "   Valeur: ", value)
            match cle:
                case "ADCO":
                    tramevalide = True
                    maintenant = datetime.datetime.now(datetime.timezone.utc)
                    compteur_variable = 0
                    compteur_trame +=1
                    if debug: print("Nouvelle trame")
                case "HCHC":
                    HCHC = int(value)
                    compteur_variable+=1
                case "HCHP":
                    HCHP = int(value)
                    compteur_variable+=1
                case "PTEC":
                    PTEC = value
                    compteur_variable+=1
                case "PAPP":
                    PAPP = int(value)
                    compteur_variable+=1
                case "MOTDETAT":
                    if tramevalide and compteur_trame > max_trame and compteur_variable == 4: # pour assurer qu on a les 4 valeurs
                        # insertion en base avec le tsz
                        if debug: print("Insertion en base: ", "tsz: ", maintenant, " HCHC: ", HCHC, "HCHP: ", HCHP, "PTEC: ", PTEC, "PAPP: ", PAPP)
                        cursor = conn.cursor()
                        query = """
                        INSERT INTO tic (tsz, HCHC, HCHP, PTEC, PAPP)
                        VALUES (%s, %s, %s, %s, %s)
                        """
                        with conn.cursor() as cursor:
                            cursor.execute(query, (maintenant, HCHC, HCHP, PTEC, PAPP))
                        conn.commit()
                        cursor.close()
                        if debug: print("Insertion en base OK")
                        # c est reparti pour un nouveau comptage
                        compteur_trame = 0
                        # time.sleep(30) # tres mauvaise idee pour limiter le nombre de trames
                        # apres la pause on continue de lire la suite du buffer
                    # nouvelle trame
                    tramevalide = False
                case "OPTARIF"| "ISOUSC"| "IINST"| "IMAX"| "HHPHC":
                    pass
                case _:
                    # ne devrait pas se produire
                    if debug: print("Cle Inconnue: ", cle)
                    tramevalide = False
        index+=1

except KeyboardInterrupt:
    if debug: print("Interrompu")
    pass
finally:
    terminal.close()
    conn.close()
if debug: print("Fin normale.")
