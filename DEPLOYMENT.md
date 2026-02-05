# 🚀 Deployment a Streamlit Cloud

## Paso 1: Crear repositorio en GitHub

1. Ve a https://github.com/new
2. Nombre del repo: `indicadores-sch-dashboard`
3. Descripción: `Dashboard interactivo de Indicadores SCH`
4. Selecciona **Public**
5. Crea el repositorio

## Paso 2: Subir archivos a GitHub

Abre **PowerShell** o **Git Bash** en la carpeta `Indicadores SCH`:

```bash
cd "c:\Users\framirez\Programacion\Indicadores SCH"

git init
git add .
git commit -m "Initial commit: Dashboard Indicadores SCH"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/indicadores-sch-dashboard.git
git push -u origin main
```

**Reemplaza `TU_USUARIO` con tu usuario de GitHub**

## Paso 3: Conectar a Streamlit Cloud

1. Ve a https://share.streamlit.io/
2. Haz login con GitHub
3. Selecciona:
   - **Repository**: `TU_USUARIO/indicadores-sch-dashboard`
   - **Branch**: `main`
   - **Main file path**: `indicadores_avanzado.py` (o `indicadores_basico.py`)
4. Clic en **Deploy**

## Paso 4: Configurar Secrets (si usas Snowflake)

Si planeas usar el dashboard de Snowflake, necesitarás agregar secrets en Streamlit Cloud:

1. Ve a tu app en https://share.streamlit.io/
2. Clic en el ⋮ (menú) → Settings
3. Pestaña **Secrets**
4. Copia el contenido de `.streamlit/secrets.toml` (sin credenciales reales - usa placeholders)

## ✅ ¡Listo!

Tu dashboard estará disponible en:
```
https://share.streamlit.io/TU_USUARIO/indicadores-sch-dashboard/main/indicadores_avanzado.py
```

---

## 📝 Notas Importantes

- El archivo Excel `Indicadores regionales 25-26.xlsx` **debe estar en el repositorio** para que funcione
- Los secretos de Snowflake se configuran en Streamlit Cloud (no en Git)
- La app se reinicia automáticamente cuando haces push a GitHub
- Primer load puede tomar ~30 segundos (normal)

---

## 🆘 Si hay problemas

1. **Error al cargar Excel**: Verifica que el archivo esté en el repo
2. **Error de conexión Snowflake**: Configura secrets en Streamlit Cloud
3. **Módulos no encontrados**: Verifica `requirements.txt`

¡Contacta si necesitas ayuda! 🎯
