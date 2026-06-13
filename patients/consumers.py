import json
from channels.generic.websocket import AsyncWebsocketConsumer

class PatientConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        # Extract the patient ID from the URL string
        self.patient_id = self.scope['url_route']['kwargs']['patient_id']
        self.room_group_name = f'patient_{self.patient_id}'

        # Join the specific patient's broadcast group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        await self.accept()

    async def disconnect(self, close_code):
        # Leave the broadcast group when the doctor closes the tab
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    # This method is triggered when data is sent to the group
    async def patient_vitals_update(self, event):
        vitals = event['vitals']
        risk_data = event['risk_data']

        # Push the data out via WebSocket to the frontend browser
        await self.send(text_data=json.dumps({
            'vitals': vitals,
            'risk_data': risk_data
        }))