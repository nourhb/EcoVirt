"""Main orchestrator loop for EcoVirt."""
import time
import signal
import sys
from typing import Optional
from utils.logger import setup_logger
from utils.metrics import collect_node_metrics
from utils.health_check import HealthChecker
from orchestrator.agent import EcoVirtEnv, create_agent, DummyAgent
from orchestrator.migrator import VMMigrator
from orchestrator.carbon_tracker import CarbonTracker
from orchestrator.predictor import WorkloadPredictor
from config.settings import RL_MODEL_PATH, RL_TRAINING_TIMESTEPS

logger = setup_logger("main")

class EcoVirtOrchestrator:
    """Main orchestrator for EcoVirt system."""
    
    def __init__(self, train_mode: bool = False):
        """
        Initialize orchestrator.
        
        Args:
            train_mode: If True, train the RL agent instead of using it
        """
        self.train_mode = train_mode
        self.running = False
        
        # Initialize components
        logger.info("Initializing EcoVirt orchestrator...")
        self.env = EcoVirtEnv()
        self.agent = create_agent(self.env, RL_MODEL_PATH)
        self.migrator = VMMigrator()
        self.carbon_tracker = CarbonTracker()
        self.predictor = WorkloadPredictor()
        self.health_checker = HealthChecker()
        
        # State tracking
        self.state = None
        self.episode_count = 0
        self.total_reward = 0.0
        
        # Perform initial health check
        health = self.health_checker.check_all()
        if not health["overall"]:
            logger.warning("Some health checks failed, but continuing...")
        else:
            logger.info("All health checks passed")
        
        logger.info("Orchestrator initialized")
    
    def train_agent(self, timesteps: Optional[int] = None):
        """Train the RL agent."""
        if timesteps is None:
            timesteps = RL_TRAINING_TIMESTEPS
        
        logger.info(f"Starting RL agent training for {timesteps} timesteps...")
        
        if isinstance(self.agent, DummyAgent):
            logger.warning("Cannot train dummy agent - skipping training")
            return
        
        try:
            self.agent.learn(total_timesteps=timesteps)
            self.agent.save(RL_MODEL_PATH)
            logger.info(f"Training completed. Model saved to {RL_MODEL_PATH}")
        except Exception as e:
            logger.error(f"Training failed: {e}")
    
    def run_episode(self):
        """Run a single orchestration episode."""
        self.state, _ = self.env.reset()
        episode_reward = 0.0
        steps = 0
        max_steps = 100
        
        while steps < max_steps:
            # Get action from agent
            action, _ = self.agent.predict(self.state, deterministic=False)
            
            # Execute action
            if action == 1:  # Migrate to cloud
                vm_id = f"vm-{steps:03d}"
                success = self.migrator.migrate_vm(vm_id, destination="aws", source="onprem")
                if success:
                    # Calculate energy saved
                    energy_saved = 0.1  # kWh (estimated)
                    self.carbon_tracker.log_migration(
                        vm_id=vm_id,
                        energy_saved_kwh=energy_saved,
                        from_node="onprem",
                        to_node="aws"
                    )
            
            elif action == 2:  # Migrate to on-prem
                vm_id = f"vm-{steps:03d}"
                success = self.migrator.migrate_vm(vm_id, destination="onprem", source="aws")
                if success:
                    energy_saved = 0.05
                    self.carbon_tracker.log_migration(
                        vm_id=vm_id,
                        energy_saved_kwh=energy_saved,
                        from_node="aws",
                        to_node="onprem"
                    )
            
            # Step environment
            self.state, reward, terminated, truncated, info = self.env.step(action)
            episode_reward += reward
            steps += 1
            
            # Log progress
            if steps % 10 == 0:
                logger.info(
                    f"Step {steps}: Reward={reward:.2f}, "
                    f"Total={episode_reward:.2f}, "
                    f"Migrations={info.get('migration_count', 0)}"
                )
            
            if terminated or truncated:
                break
            
            time.sleep(1)  # Simulate real-time operation
        
        self.episode_count += 1
        self.total_reward += episode_reward
        logger.info(f"Episode {self.episode_count} completed: Reward={episode_reward:.2f}")
    
    def run_continuous(self):
        """Run orchestrator continuously."""
        self.running = True
        logger.info("Starting continuous orchestration...")
        
        # Collect initial metrics
        collect_node_metrics("onprem")
        
        try:
            while self.running:
                # Collect current metrics
                metrics = collect_node_metrics("onprem")
                cpu = metrics.get("cpu_percent", 50.0)
                mem = metrics.get("memory_percent", 40.0)
                
                # Add to predictor
                self.predictor.add_sample(cpu, mem)
                
                # Get prediction
                predicted_load = self.predictor.predict_next()
                should_migrate, reason = self.predictor.should_migrate()
                
                if should_migrate:
                    logger.info(f"Migration recommended: {reason}, predicted_load={predicted_load:.1f}%")
                    
                    # Use RL agent to decide action
                    self.state, _ = self.env.reset()
                    action, _ = self.agent.predict(self.state, deterministic=True)
                    
                    if action == 1:  # Migrate to cloud
                        vm_id = "vm-primary"
                        self.migrator.migrate_vm(vm_id, destination="aws", source="onprem")
                        self.carbon_tracker.log_migration(
                            vm_id=vm_id,
                            energy_saved_kwh=0.1,
                            from_node="onprem",
                            to_node="aws"
                        )
                
                # Sleep before next iteration
                time.sleep(10)
        
        except KeyboardInterrupt:
            logger.info("Received interrupt signal")
        except Exception as e:
            logger.error(f"Orchestrator error: {e}", exc_info=True)
        finally:
            self.shutdown()
    
    def shutdown(self):
        """Shutdown orchestrator gracefully."""
        logger.info("Shutting down orchestrator...")
        self.running = False
        logger.info("Orchestrator stopped")

def signal_handler(sig, frame):
    """Handle shutdown signals."""
    logger.info("Received shutdown signal")
    sys.exit(0)

def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(description="EcoVirt Orchestrator")
    parser.add_argument(
        "--train",
        action="store_true",
        help="Train the RL agent"
    )
    parser.add_argument(
        "--timesteps",
        type=int,
        default=RL_TRAINING_TIMESTEPS,
        help="Number of training timesteps"
    )
    parser.add_argument(
        "--episodes",
        type=int,
        default=0,
        help="Run N episodes and exit (0 = continuous)"
    )
    
    args = parser.parse_args()
    
    # Set up signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Create orchestrator
    orchestrator = EcoVirtOrchestrator(train_mode=args.train)
    
    # Train if requested
    if args.train:
        orchestrator.train_agent(args.timesteps)
    
    # Run episodes
    if args.episodes > 0:
        for i in range(args.episodes):
            logger.info(f"Running episode {i+1}/{args.episodes}")
            orchestrator.run_episode()
            time.sleep(2)
    else:
        # Run continuously
        orchestrator.run_continuous()

if __name__ == "__main__":
    main()

