"""
LoRA/QLoRA Training Infrastructure

Parameter-efficient fine-tuning using Low-Rank Adaptation (LoRA) and
Quantized LoRA (QLoRA) for large language models.

Features:
- LoRA: Fine-tune models with minimal parameters
- QLoRA: 4-bit quantization for memory efficiency
- Conversation dataset handling
- Checkpoint management
- Training metrics tracking

Author: Cappy Intelligence Layer
Version: 1.0
"""

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from typing import Dict, Any, List, Optional, Tuple, Union
from pathlib import Path
import logging
from datetime import datetime
import json
from dataclasses import dataclass

# LoRA/PEFT imports
try:
    from peft import (
        LoraConfig,
        get_peft_model,
        TaskType,
        PeftModel,
        prepare_model_for_kbit_training
    )
    PEFT_AVAILABLE = True
except ImportError:
    PEFT_AVAILABLE = False
    logging.warning("peft library not available. Install with: pip install peft")

# Quantization imports
try:
    from transformers import BitsAndBytesConfig
    import bitsandbytes as bnb
    QUANTIZATION_AVAILABLE = True
except ImportError:
    QUANTIZATION_AVAILABLE = False
    logging.warning("bitsandbytes not available. Install with: pip install bitsandbytes")

logger = logging.getLogger(__name__)


@dataclass
class LoRAConfig:
    """Configuration for LoRA training"""
    r: int = 8  # LoRA rank
    lora_alpha: int = 32  # LoRA scaling factor
    lora_dropout: float = 0.1
    target_modules: List[str] = None  # Modules to apply LoRA to
    bias: str = "none"  # Bias training strategy
    task_type: str = "CAUSAL_LM"  # Task type
    inference_mode: bool = False


@dataclass
class TrainingConfig:
    """Training hyperparameters"""
    learning_rate: float = 2e-4
    batch_size: int = 4
    gradient_accumulation_steps: int = 4
    num_epochs: int = 3
    max_grad_norm: float = 0.3
    warmup_ratio: float = 0.03
    lr_scheduler_type: str = "cosine"
    weight_decay: float = 0.001
    optim: str = "paged_adamw_32bit"  # For QLoRA
    max_seq_length: int = 512


class ConversationDataset(Dataset):
    """Dataset for conversation fine-tuning"""

    def __init__(
        self,
        conversations: List[Dict[str, Any]],
        tokenizer,
        max_length: int = 512
    ):
        """
        Initialize conversation dataset.

        Args:
            conversations: List of conversation dicts with 'messages' field
            tokenizer: HuggingFace tokenizer
            max_length: Maximum sequence length
        """
        self.conversations = conversations
        self.tokenizer = tokenizer
        self.max_length = max_length

        logger.info(f"ConversationDataset initialized with {len(conversations)} conversations")

    def __len__(self) -> int:
        return len(self.conversations)

    def __getitem__(self, idx: int) -> Dict[str, torch.Tensor]:
        """
        Get tokenized conversation.

        Returns:
            Dict with input_ids, attention_mask, labels
        """
        conversation = self.conversations[idx]
        messages = conversation.get('messages', [])

        # Format conversation as text
        text = self._format_conversation(messages)

        # Tokenize
        encoding = self.tokenizer(
            text,
            truncation=True,
            max_length=self.max_length,
            padding='max_length',
            return_tensors='pt'
        )

        # Create labels (same as input_ids for causal LM)
        labels = encoding['input_ids'].clone()

        # Mask padding tokens in labels
        labels[labels == self.tokenizer.pad_token_id] = -100

        return {
            'input_ids': encoding['input_ids'].squeeze(0),
            'attention_mask': encoding['attention_mask'].squeeze(0),
            'labels': labels.squeeze(0)
        }

    def _format_conversation(self, messages: List[Dict[str, str]]) -> str:
        """
        Format conversation messages as text.

        Args:
            messages: List of message dicts with 'role' and 'content'

        Returns:
            Formatted conversation string
        """
        formatted = []

        for msg in messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')

            if role == 'system':
                formatted.append(f"System: {content}")
            elif role == 'user':
                formatted.append(f"User: {content}")
            elif role == 'assistant':
                formatted.append(f"Assistant: {content}")

        return "\n".join(formatted)


class LoRATrainer:
    """LoRA training pipeline for fine-tuning models"""

    def __init__(
        self,
        lora_config: Optional[LoRAConfig] = None,
        training_config: Optional[TrainingConfig] = None,
        output_dir: str = "lora_models",
        device: str = "cpu"
    ):
        """
        Initialize LoRA trainer.

        Args:
            lora_config: LoRA configuration
            training_config: Training hyperparameters
            output_dir: Directory for saving models
            device: Training device
        """
        if not PEFT_AVAILABLE:
            raise ImportError("peft library required. Install with: pip install peft")

        self.lora_config = lora_config or LoRAConfig()
        self.training_config = training_config or TrainingConfig()
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.device = torch.device(device)

        # Training tracking
        self.train_losses = []
        self.val_losses = []
        self.best_val_loss = float('inf')

        logger.info(f"LoRATrainer initialized on {self.device}")
        logger.info(f"LoRA config: r={self.lora_config.r}, alpha={self.lora_config.lora_alpha}")

    def prepare_model(
        self,
        base_model: nn.Module,
        tokenizer = None
    ) -> nn.Module:
        """
        Prepare model with LoRA adapters.

        Args:
            base_model: Base model to add LoRA to
            tokenizer: Optional tokenizer

        Returns:
            Model with LoRA adapters
        """
        from peft import LoraConfig as PeftLoraConfig

        # Determine target modules if not specified
        target_modules = self.lora_config.target_modules
        if target_modules is None:
            # Default to common attention modules
            target_modules = ["q_proj", "v_proj", "k_proj", "o_proj"]

        # Create PEFT config
        peft_config = PeftLoraConfig(
            task_type=TaskType.CAUSAL_LM,
            r=self.lora_config.r,
            lora_alpha=self.lora_config.lora_alpha,
            lora_dropout=self.lora_config.lora_dropout,
            target_modules=target_modules,
            bias=self.lora_config.bias,
            inference_mode=self.lora_config.inference_mode
        )

        # Add LoRA adapters
        model = get_peft_model(base_model, peft_config)

        # Print trainable parameters
        trainable_params, all_params = self._count_parameters(model)
        logger.info(
            f"Trainable params: {trainable_params:,} || "
            f"All params: {all_params:,} || "
            f"Trainable %: {100 * trainable_params / all_params:.2f}%"
        )

        return model

    def train(
        self,
        model: nn.Module,
        train_dataset: Dataset,
        val_dataset: Optional[Dataset] = None,
        tokenizer = None
    ) -> Dict[str, List[float]]:
        """
        Train model with LoRA.

        Args:
            model: PEFT model with LoRA adapters
            train_dataset: Training dataset
            val_dataset: Optional validation dataset
            tokenizer: Tokenizer for the model

        Returns:
            Training history
        """
        logger.info("Starting LoRA training...")

        model = model.to(self.device)
        model.train()

        # Create data loader
        train_loader = DataLoader(
            train_dataset,
            batch_size=self.training_config.batch_size,
            shuffle=True,
            num_workers=0  # Avoid multiprocessing issues
        )

        # Optimizer
        optimizer = self._create_optimizer(model)

        # Learning rate scheduler
        num_training_steps = len(train_loader) * self.training_config.num_epochs
        num_warmup_steps = int(num_training_steps * self.training_config.warmup_ratio)
        scheduler = self._create_scheduler(optimizer, num_warmup_steps, num_training_steps)

        # Training loop
        global_step = 0

        for epoch in range(self.training_config.num_epochs):
            epoch_loss = 0.0
            num_batches = 0

            for batch_idx, batch in enumerate(train_loader):
                # Move batch to device
                batch = {k: v.to(self.device) for k, v in batch.items()}

                # Forward pass
                outputs = model(**batch)
                loss = outputs.loss

                # Gradient accumulation
                loss = loss / self.training_config.gradient_accumulation_steps
                loss.backward()

                if (batch_idx + 1) % self.training_config.gradient_accumulation_steps == 0:
                    # Gradient clipping
                    torch.nn.utils.clip_grad_norm_(
                        model.parameters(),
                        self.training_config.max_grad_norm
                    )

                    # Optimizer step
                    optimizer.step()
                    scheduler.step()
                    optimizer.zero_grad()
                    global_step += 1

                epoch_loss += loss.item() * self.training_config.gradient_accumulation_steps
                num_batches += 1

                # Log progress
                if (batch_idx + 1) % 10 == 0:
                    logger.info(
                        f"Epoch {epoch+1}/{self.training_config.num_epochs} | "
                        f"Batch {batch_idx+1}/{len(train_loader)} | "
                        f"Loss: {loss.item():.4f}"
                    )

            avg_train_loss = epoch_loss / num_batches
            self.train_losses.append(avg_train_loss)

            # Validation
            if val_dataset is not None:
                val_loss = self._validate(model, val_dataset)
                self.val_losses.append(val_loss)

                logger.info(
                    f"Epoch {epoch+1} complete | "
                    f"Train Loss: {avg_train_loss:.4f} | "
                    f"Val Loss: {val_loss:.4f}"
                )

                # Save best model
                if val_loss < self.best_val_loss:
                    self.best_val_loss = val_loss
                    self._save_model(model, tokenizer, f"best_model_epoch_{epoch+1}")
            else:
                logger.info(
                    f"Epoch {epoch+1} complete | Train Loss: {avg_train_loss:.4f}"
                )

            # Save checkpoint every epoch
            self._save_model(model, tokenizer, f"checkpoint_epoch_{epoch+1}")

        logger.info("Training complete!")

        return {
            'train_losses': self.train_losses,
            'val_losses': self.val_losses
        }

    def _validate(
        self,
        model: nn.Module,
        val_dataset: Dataset
    ) -> float:
        """
        Run validation.

        Args:
            model: Model to validate
            val_dataset: Validation dataset

        Returns:
            Validation loss
        """
        model.eval()

        val_loader = DataLoader(
            val_dataset,
            batch_size=self.training_config.batch_size,
            shuffle=False
        )

        total_loss = 0.0
        num_batches = 0

        with torch.no_grad():
            for batch in val_loader:
                batch = {k: v.to(self.device) for k, v in batch.items()}
                outputs = model(**batch)
                total_loss += outputs.loss.item()
                num_batches += 1

        model.train()
        return total_loss / num_batches if num_batches > 0 else 0.0

    def _create_optimizer(self, model: nn.Module):
        """Create optimizer"""
        if self.training_config.optim == "adamw":
            return torch.optim.AdamW(
                model.parameters(),
                lr=self.training_config.learning_rate,
                weight_decay=self.training_config.weight_decay
            )
        else:
            # Default to AdamW
            return torch.optim.AdamW(
                model.parameters(),
                lr=self.training_config.learning_rate,
                weight_decay=self.training_config.weight_decay
            )

    def _create_scheduler(self, optimizer, num_warmup_steps, num_training_steps):
        """Create learning rate scheduler"""
        from torch.optim.lr_scheduler import LambdaLR

        def lr_lambda(current_step):
            if current_step < num_warmup_steps:
                return float(current_step) / float(max(1, num_warmup_steps))
            return max(
                0.0,
                float(num_training_steps - current_step) /
                float(max(1, num_training_steps - num_warmup_steps))
            )

        return LambdaLR(optimizer, lr_lambda)

    def _save_model(
        self,
        model: nn.Module,
        tokenizer,
        name: str
    ):
        """
        Save model checkpoint.

        Args:
            model: Model to save
            tokenizer: Tokenizer to save
            name: Checkpoint name
        """
        save_path = self.output_dir / name
        save_path.mkdir(parents=True, exist_ok=True)

        # Save PEFT model
        model.save_pretrained(save_path)

        # Save tokenizer
        if tokenizer is not None:
            tokenizer.save_pretrained(save_path)

        # Save training config
        config_path = save_path / "training_config.json"
        with open(config_path, 'w') as f:
            json.dump({
                'lora_config': {
                    'r': self.lora_config.r,
                    'lora_alpha': self.lora_config.lora_alpha,
                    'lora_dropout': self.lora_config.lora_dropout,
                },
                'training_config': {
                    'learning_rate': self.training_config.learning_rate,
                    'batch_size': self.training_config.batch_size,
                    'num_epochs': self.training_config.num_epochs,
                },
                'timestamp': datetime.now().isoformat()
            }, f, indent=2)

        logger.info(f"Model saved to {save_path}")

    def _count_parameters(self, model: nn.Module) -> Tuple[int, int]:
        """Count trainable and total parameters"""
        trainable_params = sum(
            p.numel() for p in model.parameters() if p.requires_grad
        )
        all_params = sum(p.numel() for p in model.parameters())
        return trainable_params, all_params


class QLoRATrainer(LoRATrainer):
    """QLoRA training with 4-bit quantization"""

    def __init__(
        self,
        lora_config: Optional[LoRAConfig] = None,
        training_config: Optional[TrainingConfig] = None,
        output_dir: str = "qlora_models",
        device: str = "cuda"
    ):
        """
        Initialize QLoRA trainer.

        Args:
            lora_config: LoRA configuration
            training_config: Training hyperparameters
            output_dir: Directory for saving models
            device: Training device (should be 'cuda')
        """
        if not QUANTIZATION_AVAILABLE:
            raise ImportError(
                "bitsandbytes required for QLoRA. "
                "Install with: pip install bitsandbytes"
            )

        super().__init__(lora_config, training_config, output_dir, device)

        logger.info("QLoRATrainer initialized with 4-bit quantization")

    def prepare_model_for_quantization(
        self,
        base_model: nn.Module
    ) -> nn.Module:
        """
        Prepare model for 4-bit quantization.

        Args:
            base_model: Base model to quantize

        Returns:
            Quantized model ready for LoRA
        """
        # Prepare for k-bit training
        model = prepare_model_for_kbit_training(base_model)

        logger.info("Model prepared for 4-bit quantization")

        return model

    def load_quantized_model(
        self,
        model_name: str,
        device_map: str = "auto"
    ):
        """
        Load model with 4-bit quantization.

        Args:
            model_name: HuggingFace model name
            device_map: Device mapping strategy

        Returns:
            Quantized model
        """
        from transformers import AutoModelForCausalLM

        # Configure 4-bit quantization
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_use_double_quant=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16
        )

        # Load model with quantization
        model = AutoModelForCausalLM.from_pretrained(
            model_name,
            quantization_config=bnb_config,
            device_map=device_map,
            trust_remote_code=True
        )

        logger.info(f"Loaded {model_name} with 4-bit quantization")

        return model


def create_lora_trainer(
    use_qlora: bool = False,
    lora_config: Optional[Dict[str, Any]] = None,
    training_config: Optional[Dict[str, Any]] = None,
    output_dir: str = "lora_models",
    device: str = "cpu"
) -> Union[LoRATrainer, QLoRATrainer]:
    """
    Factory function to create LoRA or QLoRA trainer.

    Args:
        use_qlora: Whether to use QLoRA (4-bit quantization)
        lora_config: LoRA configuration dict
        training_config: Training configuration dict
        output_dir: Output directory
        device: Training device

    Returns:
        LoRATrainer or QLoRATrainer instance
    """
    # Convert config dicts to dataclasses
    lora_cfg = LoRAConfig(**lora_config) if lora_config else None
    train_cfg = TrainingConfig(**training_config) if training_config else None

    if use_qlora:
        if not torch.cuda.is_available():
            logger.warning("CUDA not available, falling back to LoRA (no quantization)")
            return LoRATrainer(lora_cfg, train_cfg, output_dir, device)
        return QLoRATrainer(lora_cfg, train_cfg, output_dir, device)
    else:
        return LoRATrainer(lora_cfg, train_cfg, output_dir, device)
