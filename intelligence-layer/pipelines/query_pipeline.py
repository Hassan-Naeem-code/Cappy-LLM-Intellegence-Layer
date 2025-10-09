"""
Query processing pipeline
"""

import asyncio
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class QueryPipeline:
    """
    Pipeline for processing user queries through multiple stages.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize query pipeline.

        Args:
            config: Pipeline configuration
        """
        self.config = config
        self.stages = []
        self._build_pipeline()

        print(f"✅ Query Pipeline initialized with {len(self.stages)} stages")

    def _build_pipeline(self):
        """Build the processing pipeline from config"""
        pipeline_config = self.config.get('pipeline', {})
        stage_configs = pipeline_config.get('query_pipeline', {}).get('stages', [])

        for stage_config in stage_configs:
            if stage_config.get('enabled', True):
                self.stages.append({
                    'name': stage_config['name'],
                    'timeout': stage_config.get('timeout', 5.0),
                    'required': stage_config.get('required', True),
                    'retry_count': stage_config.get('retry_count', 0)
                })

    async def execute(
        self,
        query: str,
        context: Dict[str, Any],
        components: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute the query processing pipeline.

        Args:
            query: User query
            context: Processing context
            components: Dictionary of pipeline components

        Returns:
            Processing results
        """
        results = {
            'query': query,
            'stages_completed': [],
            'stages_failed': [],
            'stage_results': {},
            'metadata': {
                'start_time': datetime.utcnow().isoformat(),
                'pipeline_version': self.config.get('version', '1.0')
            }
        }

        for stage in self.stages:
            stage_name = stage['name']
            logger.info(f"Executing pipeline stage: {stage_name}")

            try:
                # Execute stage with timeout
                stage_result = await asyncio.wait_for(
                    self._execute_stage(stage_name, query, context, components),
                    timeout=stage['timeout']
                )

                results['stages_completed'].append(stage_name)
                results['stage_results'][stage_name] = stage_result

                # Update context with stage results
                context.update(stage_result.get('context_updates', {}))

            except asyncio.TimeoutError:
                logger.error(f"Stage {stage_name} timed out")
                results['stages_failed'].append({
                    'stage': stage_name,
                    'error': 'timeout',
                    'required': stage['required']
                })

                if stage['required']:
                    raise Exception(f"Required stage {stage_name} failed")

            except Exception as e:
                logger.error(f"Stage {stage_name} failed: {str(e)}")
                results['stages_failed'].append({
                    'stage': stage_name,
                    'error': str(e),
                    'required': stage['required']
                })

                if stage['required']:
                    raise

        results['metadata']['end_time'] = datetime.utcnow().isoformat()
        return results

    async def _execute_stage(
        self,
        stage_name: str,
        query: str,
        context: Dict[str, Any],
        components: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Execute a single pipeline stage.

        Args:
            stage_name: Name of the stage
            query: User query
            context: Processing context
            components: Pipeline components

        Returns:
            Stage results
        """
        # Map stage names to component methods
        stage_handlers = {
            'query_understanding': self._stage_query_understanding,
            'entity_extraction': self._stage_entity_extraction,
            'retrieval': self._stage_retrieval,
            'context_building': self._stage_context_building,
            'response_generation': self._stage_response_generation,
            'post_processing': self._stage_post_processing
        }

        handler = stage_handlers.get(stage_name)
        if not handler:
            raise ValueError(f"Unknown pipeline stage: {stage_name}")

        return await handler(query, context, components)

    async def _stage_query_understanding(
        self,
        query: str,
        context: Dict[str, Any],
        components: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Query understanding stage"""
        # Extract query intent and classify
        result = {
            'query_type': 'information_retrieval',
            'complexity': 0.5,
            'keywords': query.lower().split(),
            'context_updates': {
                'query_understood': True
            }
        }
        return result

    async def _stage_entity_extraction(
        self,
        query: str,
        context: Dict[str, Any],
        components: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Entity extraction stage"""
        entity_extractor = components.get('entity_extractor')
        entities = []

        if entity_extractor:
            entities = await entity_extractor.extract(query)

        return {
            'entities': entities,
            'entity_count': len(entities),
            'context_updates': {
                'extracted_entities': entities
            }
        }

    async def _stage_retrieval(
        self,
        query: str,
        context: Dict[str, Any],
        components: Dict[str, Any]
    ) -> Dict[str, Any]:
        """RAG retrieval stage"""
        retriever = components.get('retriever')
        documents = []

        if retriever:
            # Get query embedding from context (should be set by orchestrator)
            query_embedding = context.get('query_embedding')
            
            if query_embedding is not None:
                # Retrieve relevant documents using embedding
                documents = await retriever.retrieve(
                    query_embedding=query_embedding,
                    top_k=context.get('retrieval_k', 5)
                )
            else:
                print("⚠️ No query_embedding found in context, skipping retrieval")

        return {
            'documents': documents,
            'document_count': len(documents),
            'context_updates': {
                'retrieved_documents': documents
            }
        }

    async def _stage_context_building(
        self,
        query: str,
        context: Dict[str, Any],
        components: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Context building stage"""
        context_processor = components.get('context_processor')

        if context_processor:
            processed_context = await context_processor.build_context(
                query=query,
                retrieved_docs=context.get('retrieved_documents', []),
                conversation_history=context.get('conversation_history', []),
                entities=context.get('extracted_entities', [])
            )

            return {
                'context': processed_context.text,
                'sources': processed_context.sources,
                'context_length': len(processed_context.text),
                'context_updates': {
                    'built_context': processed_context
                }
            }

        return {'context': '', 'sources': [], 'context_length': 0}

    async def _stage_response_generation(
        self,
        query: str,
        context: Dict[str, Any],
        components: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Response generation stage"""
        llm = components.get('llm')

        if llm:
            built_context = context.get('built_context')
            response = await llm.generate(
                query=query,
                context=built_context.text if built_context else ""
            )

            return {
                'response': response.get('text', ''),
                'confidence': response.get('confidence', 0.5),
                'tokens_used': response.get('tokens_used', 0),
                'context_updates': {
                    'generated_response': response
                }
            }

        return {
            'response': 'Error: No LLM available',
            'confidence': 0.0,
            'tokens_used': 0
        }

    async def _stage_post_processing(
        self,
        query: str,
        context: Dict[str, Any],
        components: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Post-processing stage"""
        response = context.get('generated_response', {})
        response_text = response.get('text', '')

        # Basic post-processing
        processed_response = response_text.strip()

        # Add source citations if available
        sources = context.get('built_context', {})
        if hasattr(sources, 'sources') and sources.sources:
            citations = "\n\nSources:\n"
            for i, source in enumerate(sources.sources[:3], 1):
                citations += f"[{i}] {source.get('content', '')[:100]}...\n"
            processed_response += citations

        return {
            'final_response': processed_response,
            'processing_complete': True,
            'context_updates': {
                'final_response': processed_response
            }
        }

    def get_pipeline_info(self) -> Dict[str, Any]:
        """Get information about the pipeline"""
        return {
            'total_stages': len(self.stages),
            'stages': [
                {
                    'name': stage['name'],
                    'timeout': stage['timeout'],
                    'required': stage['required']
                }
                for stage in self.stages
            ],
            'version': self.config.get('version', '1.0')
        }
