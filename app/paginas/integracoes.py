import streamlit as st

from app import ui
from app.agenda import exportar_ics
from app.estado import db


def pagina() -> None:
    dados = db()
    n = dados["notificacoes"]
    ui.titulo("Integrações", "Lembretes no Google Agenda e guias pelo WhatsApp.")
    st.write("")
    a, b = st.columns(2, gap="large")
    with a, st.container(border=True, key="card_gcal"):
        ui.rotulo("01", "Google Agenda")
        st.markdown("A rotina inteira vira eventos semanais com lembrete, no celular de quem cuida.")
        n["remedios"] = st.toggle("Lembrar remédios 10 min antes", n["remedios"])
        n["compromissos"] = st.toggle("Lembrar compromissos 1 h antes", n["compromissos"])
        n["resumo"] = st.toggle("Resumo do dia às 7h", n["resumo"])
        st.download_button("Baixar agenda (.ics)", exportar_ics(dados, 10 if n["remedios"] else 0,
                                                                  60 if n["compromissos"] else 0),
                           file_name="rotina_quem_assume.ics", mime="text/calendar", type="primary",
                           width="stretch", icon=":material/calendar_month:")
        st.caption("Importe em Google Agenda › Configurações › Importar. Conexão direta (login Google) é o próximo passo.")
        st.button("Conectar conta Google", disabled=True, width="stretch", help="Em breve: OAuth + Calendar API")
    with b, st.container(border=True, key="card_wpp"):
        ui.rotulo("02", "WhatsApp")
        st.html(f'{ui.chips(["Envio do guia por link: ativo"], "menta")}'
                f'{ui.chips(["Assistente respondendo no WhatsApp: em construção"])}')
        st.markdown(
            "**Como vai funcionar**\n"
            "1. A cuidadora toca em *Enviar pelo WhatsApp* e o guia chega na conversa.\n"
            "2. O substituto pergunta (\"quais as alergias?\") direto no WhatsApp.\n"
            "3. A IA responde só com o que está no cadastro e cita a fonte. Se não souber, manda ligar para a cuidadora.\n\n"
            "**Para ligar de verdade:** WhatsApp Business Cloud API (Meta) + um webhook que chama a IA com o guia.")
        st.button("Conectar número do WhatsApp Business", disabled=True, width="stretch")
