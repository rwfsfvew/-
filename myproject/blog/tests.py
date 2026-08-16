from datetime import date
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from blog.models import ChatMessage


class ChatApplicationTests(TestCase):
    def setUp(self):
        self.client = Client()
        self.register_url = reverse('blog:register')
        self.chat_url = reverse('blog:chat')

    def test_empty_chat_displays_empty_message(self):
        """Test Requirement: If no messages, display 'Сообщений пока нет'."""
        response = self.client.get(self.chat_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Сообщений пока нет")

    def test_user_registration(self):
        """Test Requirement: User registration with name input form."""
        payload = {
            'username': 'testuser',
            'first_name': 'Аслан',
            'email': 'test@example.com',
            'password1': 'StrongPass123!',
            'password2': 'StrongPass123!',
        }
        response = self.client.post(self.register_url, payload, follow=True)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(User.objects.filter(username='testuser').exists())

    def test_send_and_display_message(self):
        """Test Requirement: Message sending and displaying in loop."""
        user = User.objects.create_user(username='chatuser', password='password123')
        self.client.login(username='chatuser', password='password123')

        msg_text = "Привет всем из теста!"
        response = self.client.post(self.chat_url, {'message': msg_text}, follow=True)
        self.assertEqual(response.status_code, 200)

        self.assertEqual(ChatMessage.objects.count(), 1)
        chat_msg = ChatMessage.objects.first()
        self.assertEqual(chat_msg.message, msg_text)
        self.assertEqual(chat_msg.author_name, 'chatuser')

        self.assertContains(response, 'chatuser')
        self.assertContains(response, msg_text)

    def test_edit_message_and_notification(self):
        """Test Requirement: Editing message displays notification to user."""
        msg = ChatMessage.objects.create(author_name='User1', message='Старый текст')
        edit_url = reverse('blog:edit_message', args=[msg.id])

        response = self.client.post(edit_url, {'message': 'Новый обновленный текст'}, follow=True)
        self.assertEqual(response.status_code, 200)

        msg.refresh_from_db()
        self.assertEqual(msg.message, 'Новый обновленный текст')
        self.assertTrue(msg.is_edited)
        self.assertContains(response, "Сообщение успешно отредактировано!")

    def test_delete_and_restore_message_and_notifications(self):
        """Test Requirement: Soft deleting (archiving) and restoring message with notifications."""
        msg = ChatMessage.objects.create(author_name='User1', message='Сообщение для удаления')
        delete_url = reverse('blog:delete_message', args=[msg.id])
        restore_url = reverse('blog:restore_message', args=[msg.id])

        # 1. Soft Delete
        response_del = self.client.get(delete_url, follow=True)
        self.assertEqual(response_del.status_code, 200)
        msg.refresh_from_db()
        self.assertTrue(msg.is_deleted)
        self.assertContains(response_del, "Сообщение успешно удалено")

        # 2. Restore
        response_res = self.client.get(restore_url, follow=True)
        self.assertEqual(response_res.status_code, 200)
        msg.refresh_from_db()
        self.assertFalse(msg.is_deleted)
        self.assertContains(response_res, "Сообщение успешно восстановлено")

    def test_filter_messages_by_date(self):
        """Test Requirement: Filter messages by date of sending."""
        msg = ChatMessage.objects.create(author_name='User1', message='Сообщение за сегодня')
        today_str = date.today().strftime('%Y-%m-%d')

        response = self.client.get(f"{self.chat_url}?date={today_str}")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Сообщение за сегодня')

        response_other = self.client.get(f"{self.chat_url}?date=2000-01-01")
        self.assertEqual(response_other.status_code, 200)
        self.assertContains(response_other, 'Сообщений пока нет')
