import 'vuetify/styles'
import '@mdi/font/css/materialdesignicons.css'
import { createVuetify } from 'vuetify'

export default createVuetify({
  theme: {
    defaultTheme: 'dark',
    themes: {
      dark: { colors: { primary: '#338ced', background: '#121212', surface: '#1c1c1c' } },
      light: { colors: { primary: '#257de0' } },
    },
  },
})
