"""
Scheduler Automático para Publicação de Notícias.
Permite agendar publicações em horários específicos ou intervalos.
"""

import logging
import schedule
import time
from typing import Callable, Optional
from automation_agent import NewsAutomationAgent
from rss_integration import RSSIntegration
from config import DEFAULT_POST_STATUS

logger = logging.getLogger(__name__)


class NewsScheduler:
    """Gerenciador de agendamento de publicações."""

    def __init__(self, agent: Optional[NewsAutomationAgent] = None):
        """Inicializa o scheduler."""
        self.agent = agent or NewsAutomationAgent()
        self.rss = RSSIntegration(agent=self.agent)
        self.scheduler = schedule.Scheduler()
        self.scheduled_jobs = []

    def schedule_simple_post(
        self,
        time_str: str,
        title: str,
        content: str,
        repeat: bool = True,
        status: str = DEFAULT_POST_STATUS,
    ) -> schedule.Job:
        """
        Agenda publicação de um post simples em horário específico.

        Args:
            time_str: Horário (formato "HH:MM", ex: "09:30")
            title: Título do post
            content: Conteúdo do post
            repeat: Se True, repete diariamente; Se False, executa uma vez

        Returns:
            Job do schedule

        Example:
            >>> scheduler = NewsScheduler()
            >>> job = scheduler.schedule_simple_post(
            ...     time_str="09:00",
            ...     title="Notícia Diária",
            ...     content="<p>Conteúdo</p>",
            ...     repeat=True
            ... )
        """

        def publish_task():
            try:
                logger.info(f"📰 Executando tarefa agendada: {title}")
                self.agent.publish_simple_news(
                    title=title,
                    content=content,
                    status=status,
                    deduplication_key=(
                        None if repeat else f"scheduled:{time_str}:{title}"
                    ),
                )
                logger.info(f"✅ Tarefa concluída")
                if not repeat:
                    return schedule.CancelJob

            except Exception as e:
                logger.error(f"❌ Erro na tarefa agendada: {str(e)}")

        job = self.scheduler.every().day.at(time_str).do(publish_task)
        self.scheduled_jobs.append(job)

        logger.info(f"✓ Tarefa agendada para {time_str}")
        return job

    def schedule_rss_feed(
        self,
        time_str: str,
        feed_url: str,
        max_entries: int = 5,
        repeat: bool = True,
        status: str = DEFAULT_POST_STATUS,
    ) -> schedule.Job:
        """
        Agenda sincronização de feed RSS.

        Args:
            time_str: Horário de execução (ex: "09:00")
            feed_url: URL do feed RSS
            max_entries: Máximo de posts por sincronização
            repeat: Se True, repete diariamente

        Returns:
            Job do schedule

        Example:
            >>> scheduler = NewsScheduler()
            >>> job = scheduler.schedule_rss_feed(
            ...     time_str="10:00",
            ...     feed_url="https://example.com/feed.xml"
            ... )
        """

        def sync_task():
            try:
                logger.info(f"📡 Sincronizando feed RSS: {feed_url}")
                posts = self.rss.publish_from_feed(
                    feed_url=feed_url,
                    max_entries=max_entries,
                    status=status,
                )
                logger.info(f"✅ {len(posts)} posts sincronizados")
                if not repeat:
                    return schedule.CancelJob

            except Exception as e:
                logger.error(f"❌ Erro na sincronização: {str(e)}")

        job = self.scheduler.every().day.at(time_str).do(sync_task)
        self.scheduled_jobs.append(job)

        logger.info(f"✓ Sincronização de RSS agendada para {time_str}")
        return job

    def schedule_every_interval(
        self,
        interval: int,
        unit: str,
        task: Callable,
        task_name: str = "Tarefa",
    ) -> schedule.Job:
        """
        Agenda uma tarefa para executar em intervalos regulares.

        Args:
            interval: Número de unidades (ex: 2 para a cada 2 horas)
            unit: Unidade de tempo ('minutes', 'hours', 'days', 'weeks')
            task: Função a executar
            task_name: Nome descritivo da tarefa

        Returns:
            Job do schedule

        Example:
            >>> def my_task():
            ...     print("Executando...")
            >>> scheduler = NewsScheduler()
            >>> job = scheduler.schedule_every_interval(
            ...     interval=3,
            ...     unit="hours",
            ...     task=my_task,
            ...     task_name="Verificação a cada 3 horas"
            ... )
        """

        if unit == "minutes":
            job = self.scheduler.every(interval).minutes.do(task)
        elif unit == "hours":
            job = self.scheduler.every(interval).hours.do(task)
        elif unit == "days":
            job = self.scheduler.every(interval).days.do(task)
        elif unit == "weeks":
            job = self.scheduler.every(interval).weeks.do(task)
        else:
            raise ValueError(f"Unidade não suportada: {unit}")

        self.scheduled_jobs.append(job)
        logger.info(f"✓ {task_name} agendado a cada {interval} {unit}")
        return job

    def run_pending(self):
        """Executa as tarefas pendentes. Chame em um loop."""
        self.scheduler.run_pending()

    def run_continuous(self, check_interval: int = 60):
        """
        Executa o scheduler continuamente.

        Args:
            check_interval: Intervalo de verificação em segundos

        Example:
            >>> scheduler = NewsScheduler()
            >>> scheduler.schedule_simple_post("09:00", "Notícia", "<p>Conteúdo</p>")
            >>> scheduler.run_continuous()  # Roda indefinidamente
        """
        if check_interval <= 0:
            raise ValueError("check_interval deve ser maior que zero")
        logger.info(f"🔄 Scheduler iniciado. Verificando a cada {check_interval}s")

        try:
            while True:
                self.run_pending()
                time.sleep(check_interval)

        except KeyboardInterrupt:
            logger.info("⚠️  Scheduler interrompido pelo usuário")

    def get_scheduled_jobs(self):
        """Retorna lista de tarefas agendadas."""
        return self.scheduled_jobs

    def cancel_all(self):
        """Cancela todas as tarefas agendadas."""
        logger.info("❌ Cancelando todas as tarefas agendadas")
        for job in self.scheduled_jobs:
            self.scheduler.cancel_job(job)
        self.scheduled_jobs.clear()

    def print_schedule(self):
        """Exibe o cronograma de tarefas agendadas."""
        print("\n" + "="*60)
        print("📅 CRONOGRAMA AGENDADO")
        print("="*60)

        if not self.scheduled_jobs:
            print("Nenhuma tarefa agendada")
            return

        for idx, job in enumerate(self.scheduled_jobs, 1):
            print(f"\n{idx}. {job.job_func.func.__name__}")
            print(f"   Próxima execução: {job.next_run}")
            print(f"   Intervalo: {job}")

        print("\n" + "="*60)


def example_daily_posts():
    """Exemplo: Publicar notícias em horários específicos."""
    print("\n" + "="*60)
    print("Exemplo 1: Publicar Notícias Diárias")
    print("="*60)

    scheduler = NewsScheduler()

    # Agendar publicações
    scheduler.schedule_simple_post(
        time_str="09:00",
        title="Notícia Matinal",
        content="<p>Atualizações da manhã</p>",
    )

    scheduler.schedule_simple_post(
        time_str="14:00",
        title="Notícia Vespertina",
        content="<p>Atualizações da tarde</p>",
    )

    scheduler.schedule_simple_post(
        time_str="19:00",
        title="Notícia Noturna",
        content="<p>Atualizações da noite</p>",
    )

    # Exibir cronograma
    scheduler.print_schedule()

    # Pergunta se quer iniciar
    start = input("\nIniciar scheduler? (s/n): ").lower()
    if start == "s":
        print("✓ Scheduler iniciado. Pressione Ctrl+C para parar.")
        scheduler.run_continuous(check_interval=30)  # Verifica a cada 30s


def example_rss_sync():
    """Exemplo: Sincronizar feeds RSS em horários regulares."""
    print("\n" + "="*60)
    print("Exemplo 2: Sincronizar RSS Periodicamente")
    print("="*60)

    scheduler = NewsScheduler()

    # Agendar sincronizações
    scheduler.schedule_rss_feed(
        time_str="08:00",
        feed_url="https://www.tecmundo.com.br/feed",
        max_entries=5,
    )

    scheduler.schedule_rss_feed(
        time_str="12:00",
        feed_url="https://www.infomoney.com.br/rss/mercados/",
        max_entries=5,
    )

    # Exibir cronograma
    scheduler.print_schedule()

    # Pergunta se quer iniciar
    start = input("\nIniciar scheduler? (s/n): ").lower()
    if start == "s":
        print("✓ Scheduler iniciado. Pressione Ctrl+C para parar.")
        scheduler.run_continuous()


def example_interval_tasks():
    """Exemplo: Tarefas com intervalos regulares."""
    print("\n" + "="*60)
    print("Exemplo 3: Tarefas em Intervalos Regulares")
    print("="*60)

    scheduler = NewsScheduler()

    def check_and_publish():
        """Função customizada para verificar e publicar."""
        logger.info("Verificando fonte de notícias...")
        # Aqui você colocaria lógica para verificar uma fonte

    # Agendar para executar a cada 2 horas
    scheduler.schedule_every_interval(
        interval=2,
        unit="hours",
        task=check_and_publish,
        task_name="Verificação de fonte",
    )

    # Agendar para executar a cada 30 minutos
    scheduler.schedule_every_interval(
        interval=30,
        unit="minutes",
        task=check_and_publish,
        task_name="Verificação rápida",
    )

    # Exibir cronograma
    scheduler.print_schedule()

    # Pergunta se quer iniciar
    start = input("\nIniciar scheduler? (s/n): ").lower()
    if start == "s":
        print("✓ Scheduler iniciado. Pressione Ctrl+C para parar.")
        scheduler.run_continuous()


def main():
    """Menu principal."""
    print("\n" + "="*60)
    print("📅 SCHEDULER DE NOTÍCIAS")
    print("="*60)
    print("\nEscolha um exemplo:")
    print("1. Publicar notícias em horários específicos")
    print("2. Sincronizar feeds RSS periodicamente")
    print("3. Tarefas em intervalos regulares")
    print("q. Sair")

    choice = input("\nOpção: ").strip().lower()

    if choice == "1":
        example_daily_posts()
    elif choice == "2":
        example_rss_sync()
    elif choice == "3":
        example_interval_tasks()
    elif choice != "q":
        print("❌ Opção inválida!")


if __name__ == "__main__":
    try:
        logging.basicConfig(level=logging.INFO)
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrompido pelo usuário")
    except Exception as e:
        logger.error(f"❌ Erro: {str(e)}")
