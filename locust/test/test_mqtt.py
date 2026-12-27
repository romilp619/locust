from locust.contrib.mqtt import MqttClient

from unittest.mock import patch

import paho.mqtt.client as mqtt
from paho.mqtt.subscribeoptions import SubscribeOptions

from .testcases import LocustTestCase


class TestMqttClientSubscribe(LocustTestCase):
    def _subscribe(self, *args, result=(mqtt.MQTTErrorCode.MQTT_ERR_SUCCESS, None), **kwargs):
        client = MqttClient(environment=self.environment)
        with patch.object(mqtt.Client, "subscribe", return_value=result):
            return client.subscribe(*args, **kwargs)

    def _entries(self):
        return {name: entry for (name, _method), entry in self.environment.stats.entries.items()}

    def test_string_topic(self):
        self._subscribe("sensors/temp", 1)
        self.assertIn("subscribe:1:sensors/temp", self._entries())

    def test_tuple_with_qos(self):
        self._subscribe(("sensors/temp", 1))
        entries = self._entries()
        self.assertIn("subscribe:1:sensors/temp", entries)
        self.assertNotIn("subscribe:0:s", entries)

    def test_tuple_with_subscribe_options(self):
        self._subscribe(("sensors/temp", SubscribeOptions(qos=2)))
        self.assertIn("subscribe:2:sensors/temp", self._entries())

    def test_list_of_tuples(self):
        self._subscribe([("sensors/temp", 1), ("sensors/humidity", 0)])
        entries = self._entries()
        self.assertIn("subscribe:1:sensors/temp", entries)
        self.assertNotIn("subscribe:0:s", entries)

    def test_string_topic_with_options(self):
        self._subscribe("sensors/temp", options=SubscribeOptions(qos=2))
        self.assertIn("subscribe:2:sensors/temp", self._entries())

    def test_failed_tuple_subscription_is_reported_with_full_topic(self):
        self._subscribe(("sensors/temp", 1), result=(mqtt.MQTTErrorCode.MQTT_ERR_NO_CONN, None))
        entry = self._entries()["subscribe:1:sensors/temp"]
        self.assertEqual(1, entry.num_failures)

    def test_tuple_subscription_with_mid_is_stored_for_callback(self):
        client = MqttClient(environment=self.environment)
        with patch.object(mqtt.Client, "subscribe", return_value=(mqtt.MQTTErrorCode.MQTT_ERR_SUCCESS, 7)):
            client.subscribe(("sensors/temp", 1))
        qos, topic, _start = client._subscribe_requests[7]
        self.assertEqual((1, "sensors/temp"), (qos, topic))
