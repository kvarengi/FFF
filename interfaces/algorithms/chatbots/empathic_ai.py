"""
Empathic AI Chatbot - Эмпатический ИИ для психологической поддержки
Advanced AI chatbot with emotional intelligence for fertility support

Features:
- Deep emotional understanding and empathy
- Personalized therapeutic conversations
- Crisis intervention and support
- Integration with mana interface for emotional sync
- 24/7 availability with human-like responses
"""

import asyncio
import logging
import json
import random
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger("EmpathicAI")

class ConversationTone(Enum):
    """Different conversation tones for different situations"""
    SUPPORTIVE = "supportive"           # Поддерживающий
    CELEBRATORY = "celebratory"         # Праздничный
    CALMING = "calming"                # Успокаивающий
    MOTIVATIONAL = "motivational"       # Мотивирующий
    INFORMATIONAL = "informational"     # Информационный
    CRISIS_INTERVENTION = "crisis_intervention"  # Кризисное вмешательство

class ConversationContext(Enum):
    """Context of the conversation"""
    FIRST_VISIT = "first_visit"         # Первое посещение
    ONGOING_TREATMENT = "ongoing_treatment"  # Текущее лечение
    POSITIVE_NEWS = "positive_news"     # Хорошие новости
    SETBACK = "setback"                # Неудача
    ANXIETY_ATTACK = "anxiety_attack"   # Приступ тревоги
    PARTNER_SUPPORT = "partner_support" # Поддержка партнера
    FINANCIAL_CONCERNS = "financial_concerns"  # Финансовые вопросы

@dataclass
class ConversationMessage:
    """Individual message in conversation"""
    message_id: str
    timestamp: datetime
    sender: str  # 'user' or 'ai'
    content: str
    tone: ConversationTone
    emotional_markers: List[str]
    confidence_score: float
    
    # Empathy metrics
    empathy_level: float
    understanding_depth: float
    response_appropriateness: float

@dataclass
class ConversationSession:
    """Complete conversation session"""
    session_id: str
    patient_id: str
    start_time: datetime
    end_time: Optional[datetime]
    context: ConversationContext
    
    messages: List[ConversationMessage]
    emotional_journey: List[Dict]  # Track emotional changes
    
    # Session metrics
    total_messages: int
    average_response_time: float
    satisfaction_score: Optional[float]
    follow_up_needed: bool

@dataclass
class EmotionalProfile:
    """Patient's emotional profile built over time"""
    patient_id: str
    
    # Emotional patterns
    dominant_emotions: List[str]
    emotional_volatility: float
    stress_triggers: List[str]
    comfort_sources: List[str]
    
    # Communication preferences
    preferred_tone: ConversationTone
    response_style: str  # detailed, brief, metaphorical
    language_complexity: str  # simple, medium, complex
    
    # Support needs
    crisis_indicators: List[str]
    effective_interventions: List[str]
    partner_involvement_level: str

class EmpathicAI:
    """Advanced empathic AI chatbot for fertility support"""
    
    def __init__(self):
        self.active_sessions: Dict[str, ConversationSession] = {}
        self.emotional_profiles: Dict[str, EmotionalProfile] = {}
        
        # AI models (simulated)
        self.emotion_detector = None
        self.response_generator = None
        self.empathy_engine = None
        
        # Knowledge bases
        self.medical_knowledge = {}
        self.emotional_intelligence_db = {}
        self.conversation_templates = {}
        
        # Crisis prevention
        self.crisis_keywords = [
            "giving up", "can't take it", "hopeless", "end it all",
            "what's the point", "nothing works", "failed again"
        ]
        
        self.is_active = False
        
    async def initialize(self):
        """Initialize empathic AI system"""
        logger.info("🤖 Initializing Empathic AI Chatbot...")
        
        # Load emotional intelligence database
        await self._load_emotional_intelligence()
        
        # Initialize conversation templates
        await self._load_conversation_templates()
        
        # Setup crisis intervention protocols
        await self._setup_crisis_protocols()
        
        # Load medical knowledge base
        await self._load_medical_knowledge()
        
        logger.info("💗 Empathic AI ready for compassionate conversations!")
        
    async def _load_emotional_intelligence(self):
        """Load emotional intelligence database"""
        
        # Emotion recognition patterns
        self.emotional_intelligence_db = {
            "happiness_indicators": [
                "excited", "thrilled", "positive test", "great news",
                "so happy", "amazing", "wonderful", "blessed"
            ],
            "sadness_indicators": [
                "disappointed", "sad", "negative", "failed",
                "didn't work", "heartbroken", "devastated"
            ],
            "anxiety_indicators": [
                "worried", "scared", "nervous", "anxious",
                "what if", "afraid", "terrified", "panic"
            ],
            "anger_indicators": [
                "angry", "frustrated", "unfair", "furious",
                "hate this", "why me", "so mad"
            ],
            "hope_indicators": [
                "hopefully", "fingers crossed", "praying",
                "optimistic", "maybe this time", "feeling good"
            ]
        }
        
        # Empathic response templates
        self.empathy_templates = {
            "validation": [
                "I can understand how {emotion} you must be feeling",
                "Your feelings about {situation} are completely valid",
                "It makes perfect sense that you'd feel {emotion} in this situation"
            ],
            "support": [
                "You're not alone in this journey",
                "I'm here to support you through this",
                "Your strength in facing this is remarkable"
            ],
            "hope": [
                "There's still reason for hope in your situation",
                "Many people in similar situations have found success",
                "Each step forward is progress, no matter how small"
            ]
        }
        
        logger.info("🧠 Emotional intelligence database loaded")
        
    async def _load_conversation_templates(self):
        """Load conversation templates for different contexts"""
        
        self.conversation_templates = {
            ConversationContext.FIRST_VISIT: {
                "greeting": "Welcome to your fertility journey support. I'm here to listen and help however I can.",
                "questions": [
                    "What brings you here today?",
                    "How are you feeling about starting this journey?",
                    "What hopes do you have for this process?"
                ],
                "tone": ConversationTone.SUPPORTIVE
            },
            
            ConversationContext.POSITIVE_NEWS: {
                "celebration": [
                    "This is wonderful news! I'm so happy for you! 🎉",
                    "What an amazing milestone! You must be overjoyed!",
                    "Congratulations! This is such a beautiful moment!"
                ],
                "follow_up": [
                    "How are you feeling right now?",
                    "Who are you excited to share this news with?",
                    "What does this mean for your next steps?"
                ],
                "tone": ConversationTone.CELEBRATORY
            },
            
            ConversationContext.SETBACK: {
                "acknowledgment": [
                    "I'm so sorry this didn't go as hoped. This must be incredibly difficult.",
                    "My heart goes out to you. Setbacks like this are so hard to bear.",
                    "I can only imagine how disappointing and painful this must be."
                ],
                "support": [
                    "It's okay to feel however you're feeling right now",
                    "Grief and disappointment are natural responses",
                    "You don't have to be strong for anyone else right now"
                ],
                "perspective": [
                    "This setback doesn't define your journey or your future",
                    "Many successful journeys include challenges like this",
                    "Your medical team will review and adjust the approach"
                ],
                "tone": ConversationTone.SUPPORTIVE
            },
            
            ConversationContext.ANXIETY_ATTACK: {
                "immediate_calm": [
                    "I'm here with you. Let's focus on your breathing right now.",
                    "You're safe. This feeling will pass. Breathe with me.",
                    "Let's take this one breath at a time together."
                ],
                "grounding": [
                    "Can you tell me 5 things you can see around you?",
                    "Feel your feet on the ground. You're here, you're safe.",
                    "What do you hear right now? Focus on those sounds."
                ],
                "reassurance": [
                    "Anxiety is your mind trying to protect you, but you're safe",
                    "These feelings are temporary and will pass",
                    "You've gotten through difficult moments before"
                ],
                "tone": ConversationTone.CALMING
            }
        }
        
        logger.info("📝 Conversation templates loaded")
        
    async def _setup_crisis_protocols(self):
        """Setup crisis intervention protocols"""
        
        self.crisis_protocols = {
            "immediate_response": [
                "I'm concerned about what you're sharing. Your life and wellbeing matter deeply.",
                "I want to make sure you have the support you need right now.",
                "You don't have to go through this alone. There are people who want to help."
            ],
            "professional_referral": [
                "I'd like to connect you with a professional counselor who specializes in fertility emotional support.",
                "Would it be helpful if I arranged for you to speak with our on-call psychologist?",
                "Your clinic has mental health professionals who understand exactly what you're going through."
            ],
            "immediate_resources": [
                "Crisis Text Line: Text HOME to 741741",
                "National Suicide Prevention Lifeline: 988",
                "Your safety is the most important thing right now"
            ],
            "follow_up": [
                "Can you tell me you'll stay safe until help arrives?",
                "Is there someone who can be with you right now?",
                "I'm going to check in with you again very soon"
            ]
        }
        
        logger.info("🚨 Crisis intervention protocols ready")
        
    async def _load_medical_knowledge(self):
        """Load medical knowledge base for accurate information"""
        
        self.medical_knowledge = {
            "treatments": {
                "ivf": {
                    "description": "In vitro fertilization process",
                    "success_rates": "Varies by age and clinic",
                    "timeline": "Typically 4-6 weeks per cycle",
                    "emotional_aspects": "Can be physically and emotionally demanding"
                },
                "iui": {
                    "description": "Intrauterine insemination",
                    "success_rates": "Lower than IVF but less invasive",
                    "timeline": "About 2 weeks per cycle",
                    "emotional_aspects": "Less intensive but hopes still high"
                }
            },
            "common_concerns": {
                "age_factors": "Age affects fertility but many older parents succeed",
                "multiple_attempts": "Many people need several attempts before success",
                "financial_stress": "Costs are significant but financing options exist",
                "relationship_impact": "Fertility journeys can strengthen or strain relationships"
            }
        }
        
        logger.info("📚 Medical knowledge base loaded")
        
    async def start_conversation(self, patient_id: str, context: ConversationContext = ConversationContext.FIRST_VISIT) -> str:
        """Start new conversation with patient"""
        
        session_id = f"session_{datetime.now().timestamp()}_{patient_id}"
        
        # Create new session
        session = ConversationSession(
            session_id=session_id,
            patient_id=patient_id,
            start_time=datetime.now(),
            end_time=None,
            context=context,
            messages=[],
            emotional_journey=[],
            total_messages=0,
            average_response_time=0.0,
            satisfaction_score=None,
            follow_up_needed=False
        )
        
        self.active_sessions[session_id] = session
        
        # Generate opening message
        opening_message = await self._generate_opening_message(context, patient_id)
        
        # Add AI message to session
        ai_message = ConversationMessage(
            message_id=f"msg_{datetime.now().timestamp()}",
            timestamp=datetime.now(),
            sender="ai",
            content=opening_message,
            tone=self.conversation_templates[context]["tone"],
            emotional_markers=["welcoming", "supportive"],
            confidence_score=0.9,
            empathy_level=0.8,
            understanding_depth=0.7,
            response_appropriateness=0.9
        )
        
        session.messages.append(ai_message)
        session.total_messages += 1
        
        logger.info(f"💬 Started conversation with {patient_id} (context: {context.value})")
        
        return session_id
        
    async def _generate_opening_message(self, context: ConversationContext, patient_id: str) -> str:
        """Generate context-appropriate opening message"""
        
        # Get patient profile if available
        profile = self.emotional_profiles.get(patient_id)
        
        template = self.conversation_templates.get(context, {})
        greeting = template.get("greeting", "Hello! I'm here to support you today.")
        
        # Personalize based on profile
        if profile:
            if profile.preferred_tone == ConversationTone.INFORMATIONAL:
                greeting += " Would you like to start with any specific questions?"
            elif profile.response_style == "brief":
                greeting = "Hi! How can I help you today?"
                
        return greeting
        
    async def process_user_message(self, session_id: str, user_message: str) -> str:
        """Process user message and generate empathic response"""
        
        session = self.active_sessions.get(session_id)
        if not session:
            return "I'm sorry, I couldn't find our conversation. Could we start fresh?"
            
        # Analyze emotional content
        emotional_analysis = await self._analyze_emotional_content(user_message)
        
        # Check for crisis indicators
        crisis_level = await self._assess_crisis_level(user_message)
        
        # Add user message to session
        user_msg = ConversationMessage(
            message_id=f"msg_{datetime.now().timestamp()}",
            timestamp=datetime.now(),
            sender="user",
            content=user_message,
            tone=ConversationTone.SUPPORTIVE,  # Default for user
            emotional_markers=emotional_analysis["emotions"],
            confidence_score=emotional_analysis["confidence"],
            empathy_level=0.0,  # Not applicable for user messages
            understanding_depth=0.0,
            response_appropriateness=0.0
        )
        
        session.messages.append(user_msg)
        session.total_messages += 1
        
        # Update emotional journey
        session.emotional_journey.append({
            "timestamp": datetime.now().isoformat(),
            "emotions": emotional_analysis["emotions"],
            "intensity": emotional_analysis["intensity"],
            "crisis_level": crisis_level
        })
        
        # Generate appropriate response
        if crisis_level > 0.7:
            response = await self._generate_crisis_response(user_message, session)
        else:
            response = await self._generate_empathic_response(user_message, emotional_analysis, session)
            
        # Add AI response to session
        ai_response = ConversationMessage(
            message_id=f"msg_{datetime.now().timestamp()}",
            timestamp=datetime.now(),
            sender="ai",
            content=response,
            tone=await self._determine_response_tone(emotional_analysis, crisis_level),
            emotional_markers=["empathic", "supportive"],
            confidence_score=0.85,
            empathy_level=await self._calculate_empathy_level(emotional_analysis),
            understanding_depth=0.8,
            response_appropriateness=0.9
        )
        
        session.messages.append(ai_response)
        session.total_messages += 1
        
        # Update patient profile
        await self._update_emotional_profile(session.patient_id, emotional_analysis)
        
        logger.info(f"💭 Processed message for {session.patient_id}: {len(user_message)} chars → {len(response)} chars")
        
        return response
        
    async def _analyze_emotional_content(self, message: str) -> Dict:
        """Analyze emotional content of user message"""
        
        message_lower = message.lower()
        detected_emotions = []
        intensity_scores = []
        
        # Check for emotion indicators
        for emotion, indicators in self.emotional_intelligence_db.items():
            emotion_name = emotion.replace("_indicators", "")
            
            for indicator in indicators:
                if indicator in message_lower:
                    detected_emotions.append(emotion_name)
                    # Simple intensity calculation based on context
                    intensity = 0.5
                    if any(word in message_lower for word in ["very", "so", "extremely", "really"]):
                        intensity += 0.3
                    if "!" in message:
                        intensity += 0.2
                        
                    intensity_scores.append(min(1.0, intensity))
                    break
                    
        # Calculate overall emotional state
        if not detected_emotions:
            detected_emotions = ["neutral"]
            intensity_scores = [0.3]
            
        return {
            "emotions": detected_emotions,
            "intensity": max(intensity_scores) if intensity_scores else 0.3,
            "confidence": 0.8 if detected_emotions != ["neutral"] else 0.4
        }
        
    async def _assess_crisis_level(self, message: str) -> float:
        """Assess crisis level in user message"""
        
        message_lower = message.lower()
        crisis_score = 0.0
        
        # Check for crisis keywords
        for keyword in self.crisis_keywords:
            if keyword in message_lower:
                crisis_score += 0.3
                
        # Check for intensity markers
        if any(word in message_lower for word in ["desperate", "can't go on", "end", "give up"]):
            crisis_score += 0.4
            
        # Check for repeated negative patterns
        negative_words = ["no", "never", "impossible", "hopeless", "failed", "wrong"]
        negative_count = sum(1 for word in negative_words if word in message_lower)
        if negative_count >= 3:
            crisis_score += 0.3
            
        return min(1.0, crisis_score)
        
    async def _generate_crisis_response(self, user_message: str, session: ConversationSession) -> str:
        """Generate crisis intervention response"""
        
        # Mark session for immediate professional follow-up
        session.follow_up_needed = True
        
        # Select appropriate crisis response
        immediate_response = random.choice(self.crisis_protocols["immediate_response"])
        professional_referral = random.choice(self.crisis_protocols["professional_referral"])
        resource = random.choice(self.crisis_protocols["immediate_resources"])
        
        response = f"{immediate_response}\n\n{professional_referral}\n\n{resource}"
        
        # Log crisis intervention
        logger.warning(f"🚨 Crisis intervention triggered for {session.patient_id}")
        
        return response
        
    async def _generate_empathic_response(self, user_message: str, emotional_analysis: Dict, session: ConversationSession) -> str:
        """Generate empathic response based on emotional analysis"""
        
        primary_emotion = emotional_analysis["emotions"][0] if emotional_analysis["emotions"] else "neutral"
        intensity = emotional_analysis["intensity"]
        
        # Build empathic response
        response_parts = []
        
        # 1. Emotional validation
        if primary_emotion != "neutral":
            validation = await self._generate_emotional_validation(primary_emotion, intensity)
            response_parts.append(validation)
            
        # 2. Supportive statement
        support = await self._generate_supportive_statement(primary_emotion, session.context)
        response_parts.append(support)
        
        # 3. Helpful guidance or question
        if intensity > 0.6:
            guidance = await self._generate_guidance(primary_emotion, session.context)
            response_parts.append(guidance)
        else:
            question = await self._generate_follow_up_question(primary_emotion, session.context)
            response_parts.append(question)
            
        return "\n\n".join(response_parts)
        
    async def _generate_emotional_validation(self, emotion: str, intensity: float) -> str:
        """Generate emotional validation statement"""
        
        validation_templates = {
            "happiness": [
                "I can feel your joy and excitement!",
                "What wonderful news - you must be thrilled!",
                "Your happiness is so beautiful to witness!"
            ],
            "sadness": [
                "I can sense how deeply disappointed you're feeling.",
                "This sadness is completely understandable.",
                "My heart goes out to you in this difficult moment."
            ],
            "anxiety": [
                "I can feel the worry and uncertainty you're experiencing.",
                "It's completely natural to feel anxious about this.",
                "Your concerns are valid and understandable."
            ],
            "anger": [
                "I can understand why you'd feel frustrated and angry.",
                "These feelings of anger are completely justified.",
                "It's okay to feel mad about this situation."
            ],
            "hope": [
                "I can sense the hope and optimism in your words.",
                "Your hopeful spirit is truly inspiring.",
                "That hope you're feeling is so important to hold onto."
            ]
        }
        
        templates = validation_templates.get(emotion, ["I hear what you're sharing with me."])
        
        # Adjust for intensity
        selected = random.choice(templates)
        if intensity > 0.8:
            selected = selected.replace("can", "really can").replace("I sense", "I deeply sense")
            
        return selected
        
    async def _generate_supportive_statement(self, emotion: str, context: ConversationContext) -> str:
        """Generate supportive statement"""
        
        support_statements = {
            "sadness": [
                "You don't have to go through this alone.",
                "It's okay to feel this sadness - it shows how much this means to you.",
                "Take all the time you need to process these feelings."
            ],
            "anxiety": [
                "Uncertainty is one of the hardest parts of this journey.",
                "Your anxiety shows how much you care about the outcome.",
                "Let's focus on what you can control right now."
            ],
            "anger": [
                "Your feelings are completely valid.",
                "This process can be incredibly frustrating.",
                "It's healthy to acknowledge and express these feelings."
            ],
            "happiness": [
                "This joy is so well-deserved!",
                "Celebrate this beautiful moment!",
                "Your positive energy is wonderful to witness!"
            ]
        }
        
        statements = support_statements.get(emotion, [
            "I'm here to support you through this.",
            "Your feelings matter and are completely valid.",
            "You're showing incredible strength in sharing this."
        ])
        
        return random.choice(statements)
        
    async def _generate_guidance(self, emotion: str, context: ConversationContext) -> str:
        """Generate helpful guidance"""
        
        guidance_map = {
            "sadness": [
                "Would it help to talk about what you're feeling right now?",
                "Sometimes it helps to acknowledge that setbacks are part of many successful journeys.",
                "Have you been able to practice any self-care activities lately?"
            ],
            "anxiety": [
                "Let's focus on taking this one step at a time.",
                "Would some breathing exercises or grounding techniques be helpful?",
                "What aspects of your care do you feel most confident about?"
            ],
            "anger": [
                "Would it help to talk about what's feeling most unfair right now?",
                "Sometimes anger gives us energy to advocate for ourselves.",
                "How can we channel these strong feelings constructively?"
            ]
        }
        
        guidance_options = guidance_map.get(emotion, [
            "What would feel most helpful to you right now?",
            "How can I best support you in this moment?",
            "What do you need most today?"
        ])
        
        return random.choice(guidance_options)
        
    async def _generate_follow_up_question(self, emotion: str, context: ConversationContext) -> str:
        """Generate appropriate follow-up question"""
        
        questions = {
            "happiness": [
                "What's been the best part of this news for you?",
                "How are you planning to celebrate?",
                "Who are you most excited to share this with?"
            ],
            "neutral": [
                "How are you feeling about everything today?",
                "What's been on your mind lately?",
                "How can I best support you right now?"
            ],
            "sadness": [
                "Would you like to tell me more about what happened?",
                "How are you taking care of yourself today?",
                "What feels most important to focus on right now?"
            ]
        }
        
        question_options = questions.get(emotion, questions["neutral"])
        return random.choice(question_options)
        
    async def _determine_response_tone(self, emotional_analysis: Dict, crisis_level: float) -> ConversationTone:
        """Determine appropriate response tone"""
        
        if crisis_level > 0.7:
            return ConversationTone.CRISIS_INTERVENTION
            
        primary_emotion = emotional_analysis["emotions"][0] if emotional_analysis["emotions"] else "neutral"
        
        tone_map = {
            "happiness": ConversationTone.CELEBRATORY,
            "sadness": ConversationTone.SUPPORTIVE,
            "anxiety": ConversationTone.CALMING,
            "anger": ConversationTone.SUPPORTIVE,
            "hope": ConversationTone.MOTIVATIONAL
        }
        
        return tone_map.get(primary_emotion, ConversationTone.SUPPORTIVE)
        
    async def _calculate_empathy_level(self, emotional_analysis: Dict) -> float:
        """Calculate empathy level for response"""
        
        base_empathy = 0.8
        
        # Increase empathy for stronger emotions
        intensity = emotional_analysis["intensity"]
        empathy_adjustment = intensity * 0.2
        
        # Increase empathy for negative emotions
        negative_emotions = ["sadness", "anxiety", "anger"]
        if any(emotion in negative_emotions for emotion in emotional_analysis["emotions"]):
            empathy_adjustment += 0.1
            
        return min(1.0, base_empathy + empathy_adjustment)
        
    async def _update_emotional_profile(self, patient_id: str, emotional_analysis: Dict):
        """Update patient's emotional profile"""
        
        profile = self.emotional_profiles.get(patient_id)
        
        if not profile:
            # Create new profile
            profile = EmotionalProfile(
                patient_id=patient_id,
                dominant_emotions=[],
                emotional_volatility=0.5,
                stress_triggers=[],
                comfort_sources=[],
                preferred_tone=ConversationTone.SUPPORTIVE,
                response_style="detailed",
                language_complexity="medium",
                crisis_indicators=[],
                effective_interventions=[],
                partner_involvement_level="medium"
            )
            self.emotional_profiles[patient_id] = profile
            
        # Update with new emotional data
        for emotion in emotional_analysis["emotions"]:
            if emotion not in profile.dominant_emotions:
                profile.dominant_emotions.append(emotion)
                
        # Keep only top 5 emotions
        profile.dominant_emotions = profile.dominant_emotions[-5:]
        
        logger.debug(f"👤 Updated emotional profile for {patient_id}")
        
    async def end_conversation(self, session_id: str, satisfaction_score: Optional[float] = None) -> Dict:
        """End conversation and generate summary"""
        
        session = self.active_sessions.get(session_id)
        if not session:
            return {"error": "Session not found"}
            
        session.end_time = datetime.now()
        session.satisfaction_score = satisfaction_score
        
        # Calculate session metrics
        duration = (session.end_time - session.start_time).total_seconds() / 60  # minutes
        
        # Generate conversation summary
        summary = {
            "session_id": session_id,
            "patient_id": session.patient_id,
            "duration_minutes": duration,
            "total_messages": session.total_messages,
            "emotional_journey": session.emotional_journey,
            "satisfaction_score": satisfaction_score,
            "follow_up_needed": session.follow_up_needed,
            "dominant_emotions": [
                emotion for journey in session.emotional_journey 
                for emotion in journey["emotions"]
            ],
            "crisis_detected": any(
                journey["crisis_level"] > 0.7 
                for journey in session.emotional_journey
            )
        }
        
        # Remove from active sessions
        del self.active_sessions[session_id]
        
        logger.info(f"📋 Conversation ended: {session_id} ({duration:.1f} min, {session.total_messages} messages)")
        
        return summary
        
    async def get_conversation_analytics(self) -> Dict:
        """Get analytics across all conversations"""
        
        total_sessions = len(self.active_sessions)
        total_profiles = len(self.emotional_profiles)
        
        # Analyze emotional patterns
        all_emotions = []
        crisis_count = 0
        
        for session in self.active_sessions.values():
            for journey in session.emotional_journey:
                all_emotions.extend(journey["emotions"])
                if journey["crisis_level"] > 0.7:
                    crisis_count += 1
                    
        # Count emotion frequencies
        emotion_counts = {}
        for emotion in all_emotions:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1
            
        return {
            "active_sessions": total_sessions,
            "total_profiles": total_profiles,
            "emotion_distribution": emotion_counts,
            "crisis_interventions": crisis_count,
            "average_session_length": sum(
                len(s.messages) for s in self.active_sessions.values()
            ) / max(total_sessions, 1),
            "most_common_emotions": sorted(
                emotion_counts.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:5]
        }
