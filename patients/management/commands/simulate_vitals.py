import time
import random
from django.core.management.base import BaseCommand
from patients.models import Patient
from patients.services.ml_inference import risk_service

# NEW IMPORTS FOR CHANNELS
from channels.layers import get_channel_layer
from asgiref.sync import async_to_sync

class Command(BaseCommand):
    help = 'Runs an infinite loop simulating ICU vitals for all patients'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.SUCCESS("Starting ICU Simulation Engine... Press Ctrl+C to stop."))
        channel_layer = get_channel_layer()
        
        while True:
            patients = Patient.objects.filter(is_active=True)
            
            for patient in patients:
                # 1. Generate new vitals
                simulated_vitals = {
                    'heart_rate': random.randint(55, 135),
                    'map': random.randint(45, 115),
                    'spo2': random.randint(80, 100),
                    'temp': round(random.uniform(35.5, 39.8), 1),
                    'respiratory_rate': random.randint(10, 35)
                }
                
                # 2. Save to database
                patient.records.create(**simulated_vitals)
                
                # 3. Run ML Inference
                ml_result = risk_service.evaluate_patient(patient, simulated_vitals)
                
                # 4. Save Event
                action = "URGENT REVIEW" if ml_result['risk_category'] == 'HIGH' else (
                         "MONITOR" if ml_result['risk_category'] == 'MEDIUM' else "STANDARD CARE")
                
                patient.critical_events.create(
                    risk_score=ml_result['risk_score'],
                    risk_category=ml_result['risk_category'],
                    recommended_action=action,
                    reason="Automated background telemetry."
                )

                # 5. THE MAGIC: Broadcast the update directly to the WebSocket via Redis
                async_to_sync(channel_layer.group_send)(
                    f'patient_{patient.id}',
                    {
                        'type': 'patient_vitals_update', 
                        'vitals': simulated_vitals,
                        'risk_data': {
                            # Cast the NumPy float to a standard Python float
                            'risk_score': float(ml_result['risk_score']), 
                            # Cast category to string just to be safe if it's a NumPy string
                            'risk_category': str(ml_result['risk_category']), 
                            'action': action
                        }
                    }
                )
                
                self.stdout.write(f"Updated {patient.name} - Risk: {ml_result['risk_category']} ({ml_result['risk_score']})")
            
            time.sleep(5)